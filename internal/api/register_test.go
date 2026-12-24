package api

import (
	"encoding/json"
	"net/http"
	"strings"
	"testing"

	"github.com/stretchr/testify/assert"
	"github.com/stretchr/testify/require"
	"github.com/tidwall/gjson"

	"github.com/photoprism/photoprism/internal/auth/acl"
	"github.com/photoprism/photoprism/internal/config"
	"github.com/photoprism/photoprism/internal/entity"
	"github.com/photoprism/photoprism/internal/form"
	"github.com/photoprism/photoprism/pkg/i18n"
	"github.com/photoprism/photoprism/pkg/txt"
)

// registerTestConfig enables self-registration for the duration of a test.
func registerTestConfig(t *testing.T, conf *config.Config) {
	t.Helper()

	conf.SetAuthMode(config.AuthModePasswd)

	orig := conf.Options().SignUp
	conf.Options().SignUp = true

	t.Cleanup(func() {
		conf.Options().SignUp = orig
		conf.SetAuthMode(config.AuthModePublic)
	})
}

// registerBody returns a JSON registration request body.
func registerBody(username, password, email, displayName string) string {
	data, err := json.Marshal(form.Register{
		UserName:    username,
		Password:    password,
		UserEmail:   email,
		DisplayName: displayName,
	})

	if err != nil {
		panic(err)
	}

	return string(data)
}

func TestRegisterUser(t *testing.T) {
	t.Run("RegistrationDisabled", func(t *testing.T) {
		app, router, conf := NewApiTest()
		conf.SetAuthMode(config.AuthModePasswd)

		orig := conf.Options().SignUp
		conf.Options().SignUp = false
		t.Cleanup(func() {
			conf.Options().SignUp = orig
			conf.SetAuthMode(config.AuthModePublic)
		})

		RegisterUser(router)

		r := PerformRequestWithBody(app, http.MethodPost, "/api/v1/register",
			registerBody("newmember0", "Secret123!", "", ""))

		assert.Equal(t, http.StatusForbidden, r.Code)
		assert.Equal(t, i18n.Source(i18n.ErrRegistrationDisabled), gjson.Get(r.Body.String(), "messageId").String())
		assert.Nil(t, entity.FindUserByName("newmember0"))
	})
	t.Run("InvalidRequestBody", func(t *testing.T) {
		app, router, conf := NewApiTest()
		registerTestConfig(t, conf)
		RegisterUser(router)

		r := PerformRequestWithBody(app, http.MethodPost, "/api/v1/register", "{bad json")

		assert.Equal(t, http.StatusBadRequest, r.Code)
	})
	t.Run("RequestTooLarge", func(t *testing.T) {
		app, router, conf := NewApiTest()
		registerTestConfig(t, conf)
		RegisterUser(router)

		body := `{"username":"toolarge","password":"` + strings.Repeat("a", int(MaxAuthRequestBytes)) + `"}`
		r := PerformRequestWithBody(app, http.MethodPost, "/api/v1/register", body)

		assert.Equal(t, http.StatusRequestEntityTooLarge, r.Code)
	})
	t.Run("InvalidUsername", func(t *testing.T) {
		app, router, conf := NewApiTest()
		registerTestConfig(t, conf)
		RegisterUser(router)

		r := PerformRequestWithBody(app, http.MethodPost, "/api/v1/register",
			registerBody("", "Secret123!", "", ""))

		assert.Equal(t, http.StatusBadRequest, r.Code)
	})
	t.Run("UsernameTooLong", func(t *testing.T) {
		app, router, conf := NewApiTest()
		registerTestConfig(t, conf)
		RegisterUser(router)

		r := PerformRequestWithBody(app, http.MethodPost, "/api/v1/register",
			registerBody(strings.Repeat("a", txt.ClipUsername+1), "Secret123!", "", ""))

		assert.Equal(t, http.StatusBadRequest, r.Code)
	})
	t.Run("InvalidEmail", func(t *testing.T) {
		app, router, conf := NewApiTest()
		registerTestConfig(t, conf)
		RegisterUser(router)

		r := PerformRequestWithBody(app, http.MethodPost, "/api/v1/register",
			registerBody("newmember1", "Secret123!", "not-an-email", ""))

		assert.Equal(t, http.StatusBadRequest, r.Code)
		assert.Nil(t, entity.FindUserByName("newmember1"))
	})
	t.Run("PasswordTooShort", func(t *testing.T) {
		app, router, conf := NewApiTest()
		registerTestConfig(t, conf)
		RegisterUser(router)

		r := PerformRequestWithBody(app, http.MethodPost, "/api/v1/register",
			registerBody("newmember2", "short", "", ""))

		assert.Equal(t, http.StatusBadRequest, r.Code)
		assert.Nil(t, entity.FindUserByName("newmember2"))
	})
	t.Run("UsernameAlreadyExists", func(t *testing.T) {
		app, router, conf := NewApiTest()
		registerTestConfig(t, conf)
		RegisterUser(router)

		r := PerformRequestWithBody(app, http.MethodPost, "/api/v1/register",
			registerBody("alice", "Secret123!", "", ""))

		assert.Equal(t, http.StatusConflict, r.Code)
		assert.Equal(t, i18n.Source(i18n.ErrAlreadyExists), gjson.Get(r.Body.String(), "messageId").String())
	})
	t.Run("Success", func(t *testing.T) {
		app, router, conf := NewApiTest()
		registerTestConfig(t, conf)
		RegisterUser(router)

		r := PerformRequestWithBody(app, http.MethodPost, "/api/v1/register",
			registerBody("newmember3", "Secret123!", "newmember3@example.com", "New Member"))

		require.Equal(t, http.StatusCreated, r.Code)
		assert.Equal(t, i18n.Source(i18n.MsgAccountCreated), gjson.Get(r.Body.String(), "messageId").String())

		m := entity.FindUserByName("newmember3")
		require.NotNil(t, m)
		assert.Equal(t, acl.RoleUser, m.AclRole())
		assert.False(t, m.IsAdmin())
		assert.False(t, m.SuperAdmin)
		assert.True(t, m.CanLogin)
		assert.Equal(t, "newmember3@example.com", m.UserEmail)

		// The new account can sign in with the chosen password.
		authToken := AuthenticateUser(app, router, "newmember3", "Secret123!")
		assert.NotEmpty(t, authToken)
	})
	t.Run("PrivilegedFieldsIgnored", func(t *testing.T) {
		app, router, conf := NewApiTest()
		registerTestConfig(t, conf)
		RegisterUser(router)

		body := `{"username":"newmember4","password":"Secret123!","role":"super_admin","SuperAdmin":true,"UserRole":"super_admin","CanLogin":false,"id":1}`
		r := PerformRequestWithBody(app, http.MethodPost, "/api/v1/register", body)

		require.Equal(t, http.StatusCreated, r.Code)

		m := entity.FindUserByName("newmember4")
		require.NotNil(t, m)
		assert.Equal(t, acl.RoleUser, m.AclRole())
		assert.False(t, m.IsAdmin())
		assert.False(t, m.SuperAdmin)
		assert.True(t, m.CanLogin)
	})
}
