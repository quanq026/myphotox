package form

// Register represents the self-registration form for a new local user account.
// Privileged fields such as the user role or super admin status are intentionally not
// part of this form, so a registration request can never set them.
type Register struct {
	UserName    string `json:"username,omitempty"`
	Password    string `json:"password,omitempty"` //nolint:gosec // G117: Expected user-supplied credential field.
	UserEmail   string `json:"email,omitempty"`
	DisplayName string `json:"displayName,omitempty"`
}
