package acl

import "sync"

// RulesMutex guards concurrent updates to the ACL rules.
var RulesMutex = &sync.Mutex{}

// Rules specifies granted permissions by Resource and Role.
var Rules = ACL{
	ResourceFiles: Roles{
		RoleAdmin:   GrantFullAccess,
		RoleUser:    GrantViewSearchLibrary,
		RoleGuest:   GrantViewShared,
		RoleVisitor: GrantViewShared,
		RoleClient:  GrantFullAccess,
	},
	ResourceFolders: Roles{
		RoleAdmin:   GrantFullAccess,
		RoleUser:    GrantViewSearchLibrary,
		RoleGuest:   GrantSearchShared,
		RoleVisitor: GrantSearchShared,
		RoleClient:  GrantFullAccess,
	},
	ResourceShares: Roles{
		RoleAdmin:  GrantFullAccess,
		RoleClient: GrantFullAccess,
	},
	ResourcePhotos: GrantDefaults,
	ResourceVideos: GrantDefaults,
	ResourceFavorites: Roles{
		RoleAdmin:  GrantFullAccess,
		RoleClient: GrantFullAccess,
	},
	ResourceAlbums: Roles{
		RoleAdmin:    GrantFullAccess,
		RoleUser:     GrantUserAlbums,
		RoleGuest:    GrantReactShared,
		RoleVisitor:  GrantViewShared,
		RoleInstance: GrantSearchShared,
		RoleService:  GrantSearchShared,
		RolePortal:   GrantFullAccess,
		RoleClient:   GrantFullAccess,
	},
	ResourceMoments: Roles{
		RoleAdmin:   GrantFullAccess,
		RoleUser:    GrantViewSearchLibrary,
		RoleGuest:   GrantSearchShared,
		RoleVisitor: GrantSearchShared,
		RoleClient:  GrantFullAccess,
	},
	ResourceCalendar: Roles{
		RoleAdmin:   GrantFullAccess,
		RoleUser:    GrantViewSearchLibrary,
		RoleGuest:   GrantSearchShared,
		RoleVisitor: GrantSearchShared,
		RoleClient:  GrantFullAccess,
	},
	ResourcePeople: Roles{
		RoleAdmin:  GrantFullAccess,
		RoleUser:   GrantViewSearchLibrary,
		RoleClient: GrantFullAccess,
	},
	ResourcePlaces: Roles{
		RoleAdmin:    GrantFullAccess,
		RoleUser:     GrantViewSearchLibrary,
		RoleGuest:    GrantReactShared,
		RoleVisitor:  GrantViewShared,
		RoleInstance: GrantUseOwn,
		RoleService:  GrantUseOwn,
		RolePortal:   GrantUseOwn,
		RoleClient:   GrantFullAccess,
	},
	ResourceLabels: Roles{
		RoleAdmin:  GrantFullAccess,
		RoleUser:   GrantViewSearchLibrary,
		RoleClient: GrantFullAccess,
	},
	ResourceCameras: Roles{
		RoleAdmin:   GrantFullAccess,
		RoleUser:    GrantViewSearchLibrary,
		RoleService: GrantFullAccess,
		RoleClient:  GrantFullAccess,
	},
	ResourceLenses: Roles{
		RoleAdmin:   GrantFullAccess,
		RoleUser:    GrantViewSearchLibrary,
		RoleService: GrantFullAccess,
		RoleClient:  GrantFullAccess,
	},
	ResourceConfig: Roles{
		RoleAdmin:   GrantFullAccess,
		RolePortal:  GrantFullAccess,
		RoleClient:  GrantViewOwn,
		RoleDefault: GrantViewOwn,
	},
	ResourceSettings: Roles{
		RoleAdmin:   GrantFullAccess,
		RoleUser:    GrantViewUpdateOwn,
		RoleGuest:   GrantViewUpdateOwn,
		RoleVisitor: GrantViewOwn,
		RolePortal:  GrantFullAccess,
		RoleClient:  GrantViewUpdateOwn,
	},
	ResourceServices: Roles{
		RoleAdmin:  GrantFullAccess,
		RolePortal: GrantFullAccess,
	},
	ResourcePasscode: Roles{
		RoleAdmin:  GrantFullAccess,
		RolePortal: GrantFullAccess,
		RoleUser:   GrantConfigureOwn,
		RoleGuest:  GrantConfigureOwn,
	},
	ResourcePassword: Roles{
		RoleAdmin:  GrantFullAccess,
		RolePortal: GrantFullAccess,
		RoleUser:   GrantUpdateOwn,
		RoleGuest:  GrantUpdateOwn,
	},
	ResourceUsers: Roles{
		RoleAdmin:    GrantManageOwn,
		RoleUser:     GrantViewUpdateOwn,
		RoleGuest:    GrantViewUpdateOwn,
		RoleInstance: GrantViewOwn,
		RoleService:  GrantViewOwn,
		RolePortal:   GrantFullAccess,
		RoleClient:   GrantViewOwn,
	},
	ResourceSessions: Roles{
		RoleAdmin:   GrantManageOwn,
		RolePortal:  GrantFullAccess,
		RoleDefault: GrantOwn,
	},
	// ResourceClients grants no role, so ResourceDefault does not apply: clients are managed with the CLI.
	ResourceClients: Roles{},
	ResourceLogs: Roles{
		RoleAdmin:  GrantFullAccess,
		RolePortal: GrantFullAccess,
		RoleClient: GrantFullAccess,
	},
	ResourceApi: Roles{
		RoleAdmin:  GrantFullAccess,
		RoleClient: GrantPublishOwn,
	},
	ResourceWebDAV: Roles{
		RoleAdmin:  GrantFullAccess,
		RolePortal: GrantFullAccess,
		RoleClient: GrantFullAccess,
	},
	ResourceWebhooks: Roles{
		RoleAdmin:  GrantFullAccess,
		RoleClient: GrantPublishOwn,
	},
	ResourceMetrics: Roles{
		RoleAdmin:   GrantFullAccess,
		RoleService: GrantViewAll,
		RolePortal:  GrantViewAll,
		RoleClient:  GrantViewAll,
	},
	ResourceVision: Roles{
		RoleAdmin:    GrantFullAccess,
		RoleInstance: GrantUseOwn,
		RoleService:  GrantUseOwn,
		RolePortal:   GrantUseOwn,
		RoleClient:   GrantUseOwn,
	},
	ResourceCluster: Roles{
		RoleAdmin:    GrantFullAccess,
		RoleInstance: GrantSearchDownloadUpdateOwn,
		RoleService:  GrantSearchDownloadUpdateOwn,
		RolePortal:   GrantFullAccess,
		RoleClient:   GrantSearchDownloadUpdateOwn,
	},
	ResourceFeedback: Roles{
		RoleAdmin: GrantFullAccess,
	},
	ResourceMCP: Roles{
		RoleAdmin:    GrantFullAccess,
		RoleInstance: GrantSearchAll,
		RoleService:  GrantSearchAll,
		RolePortal:   GrantSearchAll,
		RoleClient:   GrantSearchAll,
	},
	ResourceDefault: Roles{
		RoleAdmin:    GrantFullAccess,
		RoleInstance: GrantNone,
		RoleService:  GrantNone,
		RolePortal:   GrantNone,
		RoleClient:   GrantNone,
	},
}
