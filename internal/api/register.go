package api

import (
	"net/http"
	"strings"

	"github.com/gin-gonic/gin"

	"github.com/photoprism/photoprism/internal/auth/acl"
	"github.com/photoprism/photoprism/internal/entity"
	"github.com/photoprism/photoprism/internal/event"
	"github.com/photoprism/photoprism/internal/form"
	"github.com/photoprism/photoprism/internal/photoprism/get"
	"github.com/photoprism/photoprism/internal/server/limiter"
	"github.com/photoprism/photoprism/pkg/authn"
	"github.com/photoprism/photoprism/pkg/clean"
	"github.com/photoprism/photoprism/pkg/http/header"
	"github.com/photoprism/photoprism/pkg/i18n"
	"github.com/photoprism/photoprism/pkg/log/status"
	"github.com/photoprism/photoprism/pkg/txt"
)

// RegisterUser creates a new local user account when self-registration is enabled
// with PHOTOPRISM_SIGNUP (or the corresponding --signup flag / SignUp option).
//
//	@Summary	create a new user account
//	@Tags		Authentication
//	@Accept		json
//	@Produce	json
//	@Param		account				body		form.Register	true	"registration details"
//	@Success	201					{object}	i18n.Response
//	@Failure	400,403,409,413,429	{object}	i18n.Response
//	@Router		/api/v1/register [post]
func RegisterUser(router *gin.RouterGroup) {
	router.POST("/register", func(c *gin.Context) {
		clientIp := ClientIP(c)
		conf := get.Config()

		// Self-registration must be explicitly enabled via PHOTOPRISM_SIGNUP (or --signup).
		if !conf.SignUp() {
			event.AuditWarn([]string{clientIp, "create account", authn.ErrRegistrationDisabled.Error()})
			Abort(c, http.StatusForbidden, i18n.ErrRegistrationDisabled)
			return
		}

		// Prevent CDNs from caching this endpoint.
		if header.IsCdn(c.Request) {
			AbortNotFound(c)
			return
		}

		// Disable caching of responses.
		c.Header(header.CacheControl, header.CacheControlNoStore)

		// Limit the request body size and parse the submitted form values.
		LimitRequestBodyBytes(c, MaxAuthRequestBytes)

		var frm form.Register

		if err := c.BindJSON(&frm); err != nil {
			if IsRequestBodyTooLarge(err) {
				event.AuditWarn([]string{clientIp, "create account", "request too large", status.Error(err)})
				AbortRequestTooLarge(c, i18n.ErrBadRequest)
				return
			}

			event.AuditWarn([]string{clientIp, "create account", "invalid request", status.Error(err)})
			AbortBadRequest(c, err)
			return
		}

		// Check the rate limit and reserve tokens; failed attempts are not refunded.
		r := limiter.Login.Request(clientIp)

		if r.Reject() || limiter.Auth.Reject(clientIp) {
			limiter.AbortJSON(c)
			return
		}

		userName := clean.Username(frm.UserName)
		password := frm.Password
		email := strings.TrimSpace(frm.UserEmail)
		userEmail := clean.Email(email)
		displayName := clean.Name(frm.DisplayName)

		// Validate the submitted account values.
		switch {
		case userName == "" || len(userName) > txt.ClipUsername:
			event.AuditWarn([]string{clientIp, "create account", "invalid username"})
			AbortInvalidName(c)
			return
		case email != "" && userEmail == "":
			event.AuditWarn([]string{clientIp, "create account", clean.LogQuote(userName), "invalid email"})
			AbortInvalidName(c)
			return
		case len([]rune(password)) < conf.PasswordLength() || len(password) > txt.ClipPassword:
			event.AuditWarn([]string{clientIp, "create account", clean.LogQuote(userName), "invalid password"})
			Abort(c, http.StatusBadRequest, i18n.ErrInvalidPassword)
			return
		}

		// Refuse usernames that are already in use, including deleted accounts that can be restored.
		if _, held := entity.FindRestorableUser(userName); held {
			event.AuditWarn([]string{clientIp, "create account", clean.LogQuote(userName), status.Denied})
			Abort(c, http.StatusConflict, i18n.ErrAlreadyExists, userName)
			return
		}

		// Respect the configured user quota, if any.
		if conf.UsersQuotaReached(acl.RoleUser) {
			event.AuditWarn([]string{clientIp, "create account", clean.LogQuote(userName), authn.ErrUsersQuotaExceeded.Error()})
			AbortQuotaExceeded(c)
			return
		}

		// New accounts receive the restricted user role, which grants read-only access to the shared
		// library and management of their own albums, but never admin or super admin privileges. The
		// role is assigned here and cannot be supplied by the request, so visitors cannot escalate.
		f := form.User{
			UserName:     userName,
			AuthProvider: authn.ProviderDefault.String(),
			UserEmail:    userEmail,
			DisplayName:  displayName,
			UserRole:     acl.RoleUser.String(),
			CanLogin:     true,
			Password:     password,
		}

		if err := entity.AddUser(f); err != nil {
			if entity.IsUserValidationError(err) {
				event.AuditWarn([]string{clientIp, "create account", clean.LogQuote(userName), status.Error(err)})
				Abort(c, http.StatusBadRequest, i18n.ErrInvalidName)
				return
			}

			event.AuditErr([]string{clientIp, "create account", clean.LogQuote(userName), status.Error(err)})
			AbortUnexpectedError(c)
			return
		}

		// Successful registrations get their rate limit tokens back.
		r.Success()

		// Log the new account without credentials.
		event.AuditInfo([]string{clientIp, "create account", clean.LogQuote(userName), status.Created})

		// Return success response.
		c.JSON(http.StatusCreated, i18n.NewResponse(http.StatusCreated, i18n.MsgAccountCreated))
	})
}
