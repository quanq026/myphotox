package form

import (
	"encoding/json"
	"testing"

	"github.com/stretchr/testify/assert"
	"github.com/stretchr/testify/require"
)

func TestRegister_Unmarshal(t *testing.T) {
	t.Run("ValidFields", func(t *testing.T) {
		var frm Register
		err := json.Unmarshal([]byte(`{"username":"newmember","password":"Secret123!","email":"newmember@example.com","displayName":"New Member"}`), &frm)
		require.NoError(t, err)
		assert.Equal(t, "newmember", frm.UserName)
		assert.Equal(t, "Secret123!", frm.Password)
		assert.Equal(t, "newmember@example.com", frm.UserEmail)
		assert.Equal(t, "New Member", frm.DisplayName)
	})
	t.Run("PrivilegedFieldsNotBound", func(t *testing.T) {
		body := `{"username":"attacker","password":"Secret123!","role":"super_admin","SuperAdmin":true,"UserRole":"super_admin","CanLogin":false,"id":1}`
		var frm Register
		require.NoError(t, json.Unmarshal([]byte(body), &frm))
		assert.Equal(t, "attacker", frm.UserName)

		// The registration form has no privileged fields, so the decoded struct
		// contains only the supported account fields.
		data, err := json.Marshal(frm)
		require.NoError(t, err)

		var values map[string]any
		require.NoError(t, json.Unmarshal(data, &values))
		assert.NotContains(t, values, "role")
		assert.NotContains(t, values, "SuperAdmin")
		assert.NotContains(t, values, "UserRole")
		assert.NotContains(t, values, "CanLogin")
		assert.NotContains(t, values, "id")
	})
}
