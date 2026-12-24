package api

import (
	"github.com/photoprism/photoprism/internal/auth/acl"
	"github.com/photoprism/photoprism/internal/entity"
)

// albumViewableBySession reports whether the session may view or download the given album. The row
// policy lives on the entity, so a picture that names its albums answers the same question.
func albumViewableBySession(s *entity.Session, album entity.Album) bool {
	return album.VisibleToSession(s)
}

// albumShareRequired reports whether the session lacks a share required to mutate the album, refusing
// restricted users (visitors, unregistered, shared-access-only). Unlike albumViewableBySession there is
// no self-owned exception — creating an album grants no right to modify it without a share.
func albumShareRequired(s *entity.Session, uid string) bool {
	return (s.HasSharedAccessOnly(acl.ResourceAlbums) || s.NotRegistered()) && !s.HasShare(uid)
}

// albumEditableBySession reports whether the session may modify the album. Sessions whose role grants
// whole-library access to albums (admins and full-access clients) may modify any album; all other
// accounts, such as self-registered users, may only modify albums they own.
func albumEditableBySession(s *entity.Session, album entity.Album) bool {
	if s == nil {
		return false
	} else if s.GrantsAny(acl.ResourceAlbums, acl.Permissions{acl.AccessAll, acl.AccessLibrary}) {
		return true
	}

	return s.IsRegistered() && album.CreatedBy != "" && album.CreatedBy == s.UserUID
}
