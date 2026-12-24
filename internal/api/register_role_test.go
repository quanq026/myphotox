package api

import (
	"net/http"
	"testing"

	"github.com/stretchr/testify/assert"
	"github.com/stretchr/testify/require"
	"github.com/tidwall/gjson"

	"github.com/photoprism/photoprism/internal/auth/acl"
	"github.com/photoprism/photoprism/internal/entity"
	"github.com/photoprism/photoprism/internal/form"
)

// TestRoleUser_ACL pins the restricted permissions assigned to self-registered accounts: read-only
// access to the shared library, management of their own albums, and no administrative permissions.
func TestRoleUser_ACL(t *testing.T) {
	assert.Contains(t, acl.UserRoles, acl.RoleUser.String())
	assert.True(t, acl.IsFederatedRole(acl.RoleUser))
	assert.False(t, acl.IsAdminRole(acl.RoleUser))

	// Read-only library access.
	assert.True(t, acl.Rules.Allow(acl.ResourcePhotos, acl.RoleUser, acl.AccessLibrary))
	assert.True(t, acl.Rules.Allow(acl.ResourcePhotos, acl.RoleUser, acl.ActionSearch))
	assert.True(t, acl.Rules.Allow(acl.ResourcePhotos, acl.RoleUser, acl.ActionView))
	assert.True(t, acl.Rules.Allow(acl.ResourcePhotos, acl.RoleUser, acl.ActionDownload))
	assert.False(t, acl.Rules.Allow(acl.ResourcePhotos, acl.RoleUser, acl.AccessPrivate))
	assert.False(t, acl.Rules.Allow(acl.ResourcePhotos, acl.RoleUser, acl.ActionUpdate))
	assert.False(t, acl.Rules.Allow(acl.ResourcePhotos, acl.RoleUser, acl.ActionDelete))
	assert.False(t, acl.Rules.Allow(acl.ResourcePhotos, acl.RoleUser, acl.ActionManage))
	assert.False(t, acl.Rules.Allow(acl.ResourcePhotos, acl.RoleUser, acl.ActionUpload))

	// Own album management without whole-library album access.
	assert.True(t, acl.Rules.Allow(acl.ResourceAlbums, acl.RoleUser, acl.AccessOwn))
	assert.True(t, acl.Rules.Allow(acl.ResourceAlbums, acl.RoleUser, acl.ActionView))
	assert.True(t, acl.Rules.Allow(acl.ResourceAlbums, acl.RoleUser, acl.ActionSearch))
	assert.True(t, acl.Rules.Allow(acl.ResourceAlbums, acl.RoleUser, acl.ActionCreate))
	assert.True(t, acl.Rules.Allow(acl.ResourceAlbums, acl.RoleUser, acl.ActionUpdate))
	assert.True(t, acl.Rules.Allow(acl.ResourceAlbums, acl.RoleUser, acl.ActionDelete))
	assert.False(t, acl.Rules.Allow(acl.ResourceAlbums, acl.RoleUser, acl.AccessAll))
	assert.False(t, acl.Rules.Allow(acl.ResourceAlbums, acl.RoleUser, acl.AccessLibrary))

	// No administrative permissions.
	assert.False(t, acl.Rules.Allow(acl.ResourceUsers, acl.RoleUser, acl.ActionManage))
	assert.False(t, acl.Rules.Allow(acl.ResourceUsers, acl.RoleUser, acl.AccessAll))
	assert.False(t, acl.Rules.Allow(acl.ResourceConfig, acl.RoleUser, acl.ActionUpdate))
	assert.False(t, acl.Rules.Allow(acl.ResourceConfig, acl.RoleUser, acl.ActionManage))
	assert.False(t, acl.Rules.Allow(acl.ResourceServices, acl.RoleUser, acl.ActionCreate))
	assert.False(t, acl.Rules.Allow(acl.ResourceLogs, acl.RoleUser, acl.ActionView))
	assert.False(t, acl.Rules.Allow(acl.ResourceMetrics, acl.RoleUser, acl.ActionView))
	assert.False(t, acl.Rules.Allow(acl.ResourceWebDAV, acl.RoleUser, acl.ActionDownload))
	assert.False(t, acl.Rules.Allow(acl.ResourceCluster, acl.RoleUser, acl.ActionManage))
}

// TestRegisterUser_AlbumOwnership verifies that self-registered accounts receive the user role,
// can browse the shared library and manage their own albums, and cannot read or modify another
// account's albums or profile.
func TestRegisterUser_AlbumOwnership(t *testing.T) {
	app, router, conf := NewApiTest()
	registerTestConfig(t, conf)

	RegisterUser(router)
	CreateSession(router)
	CreateAlbum(router)
	GetAlbum(router)
	UpdateAlbum(router)
	DeleteAlbum(router)
	SearchPhotos(router)
	UpdateUser(router)

	for _, name := range []string{"roleuser-a", "roleuser-b"} {
		r := PerformRequestWithBody(app, http.MethodPost, "/api/v1/register",
			registerBody(name, "Secret123!", "", ""))
		require.Equal(t, http.StatusCreated, r.Code, r.Body.String())
	}

	userA := entity.FindUserByName("roleuser-a")
	userB := entity.FindUserByName("roleuser-b")
	require.NotNil(t, userA)
	require.NotNil(t, userB)

	assert.Equal(t, acl.RoleUser, userA.AclRole())
	assert.Equal(t, acl.RoleUser, userB.AclRole())
	assert.False(t, userA.IsAdmin())
	assert.False(t, userB.IsAdmin())
	assert.False(t, userA.SuperAdmin)
	assert.False(t, userB.SuperAdmin)

	login := func(username string) string {
		r := PerformRequestWithBody(app, http.MethodPost, "/api/v1/session", form.AsJson(form.Login{
			Username: username,
			Password: "Secret123!",
		}))
		require.Equal(t, http.StatusOK, r.Code, r.Body.String())
		token := gjson.Get(r.Body.String(), "access_token").String()
		require.NotEmpty(t, token)
		return token
	}

	tokenA := login("roleuser-a")
	tokenB := login("roleuser-b")

	// The user role keeps access to the shared photo library (demo browsing).
	r := AuthenticatedRequest(app, http.MethodGet, "/api/v1/photos?count=1", tokenB)
	assert.Equal(t, http.StatusOK, r.Code)

	// User A creates an album they own.
	r = AuthenticatedRequestWithBody(app, http.MethodPost, "/api/v1/albums",
		`{"Title":"Role User Album A","Favorite":false}`, tokenA)
	require.Equal(t, http.StatusCreated, r.Code, r.Body.String())
	albumUID := gjson.Get(r.Body.String(), "UID").String()
	require.NotEmpty(t, albumUID)
	t.Cleanup(func() {
		_ = entity.UnscopedDb().Where("album_uid = ?", albumUID).Delete(&entity.Album{}).Error
	})

	// User A can view and update their own album.
	assert.Equal(t, http.StatusOK, AuthenticatedRequest(app, http.MethodGet, "/api/v1/albums/"+albumUID, tokenA).Code)
	r = AuthenticatedRequestWithBody(app, http.MethodPut, "/api/v1/albums/"+albumUID,
		`{"Title":"Role User Album A Updated"}`, tokenA)
	assert.Equal(t, http.StatusOK, r.Code)

	// User B cannot read, update, or delete another user's album.
	assert.Equal(t, http.StatusNotFound, AuthenticatedRequest(app, http.MethodGet, "/api/v1/albums/"+albumUID, tokenB).Code)
	assert.Equal(t, http.StatusNotFound, AuthenticatedRequestWithBody(app, http.MethodPut, "/api/v1/albums/"+albumUID,
		`{"Title":"Hijacked Album"}`, tokenB).Code)
	assert.Equal(t, http.StatusNotFound, AuthenticatedRequest(app, http.MethodDelete, "/api/v1/albums/"+albumUID, tokenB).Code)

	// The album is unchanged for its owner.
	r = AuthenticatedRequest(app, http.MethodGet, "/api/v1/albums/"+albumUID, tokenA)
	require.Equal(t, http.StatusOK, r.Code)
	assert.Equal(t, "Role User Album A Updated", gjson.Get(r.Body.String(), "Title").String())

	// User B cannot modify another user's profile, and a user cannot promote their own role.
	assert.Equal(t, http.StatusForbidden, AuthenticatedRequestWithBody(app, http.MethodPut,
		"/api/v1/users/"+userA.UserUID, `{"DisplayName":"Hijacked"}`, tokenB).Code)
	assert.Equal(t, http.StatusForbidden, AuthenticatedRequestWithBody(app, http.MethodPut,
		"/api/v1/users/"+userA.UserUID, `{"Role":"admin"}`, tokenA).Code)
	assert.Equal(t, acl.RoleUser, entity.FindUserByUID(userA.UserUID).AclRole())

	// User A can delete their own album.
	assert.Equal(t, http.StatusOK, AuthenticatedRequest(app, http.MethodDelete, "/api/v1/albums/"+albumUID, tokenA).Code)
}
