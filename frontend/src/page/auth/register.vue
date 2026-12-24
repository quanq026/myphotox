<template>
  <v-container id="auth-register" theme="login" fluid fill-height class="auth-login wallpaper background-welcome pa-6" :style="wallpaper()">
    <v-theme-provider theme="login">
      <div class="auth-language">
        <v-select
          v-model="settings.ui.language"
          :label="$gettext('Language')"
          :aria-label="$gettext('Language')"
          prepend-inner-icon="mdi-web"
          :items="options.Languages()"
          item-title="text"
          item-value="value"
          rounded="pill"
          density="compact"
          :menu-props="{ maxHeight: 346 }"
          flat
          hide-details
          variant="outlined"
          class="input-language"
          @update:model-value="onChangeLanguage"
        ></v-select>
      </div>
      <v-row id="auth-layout" class="auth-layout">
        <v-col cols="12" sm="9" md="6" lg="5" xl="3">
          <v-form ref="form" class="auth-register-form" accept-charset="UTF-8" @submit.prevent="onRegister">
            <v-card id="auth-register-box" class="elevation-12 auth-login-box pa-1 blur-7">
              <v-card-text>
                <p-auth-header></p-auth-header>
                <div class="text-subtitle-1 text-center mb-3">{{ $gettext("Create Account") }}</div>
                <v-row class="align-start" density="compact">
                  <v-col cols="12" class="pb-1">
                    <v-text-field
                      id="auth-username"
                      v-model="username"
                      :disabled="loading"
                      :placeholder="$gettext('Username')"
                      :autofocus="true"
                      name="username"
                      variant="solo"
                      density="comfortable"
                      type="text"
                      hide-details
                      autocorrect="off"
                      autocapitalize="none"
                      autocomplete="username"
                      class="input-username text-selectable"
                      prepend-inner-icon="mdi-account"
                      @keyup.enter="onRegister"
                    ></v-text-field>
                  </v-col>
                  <v-col cols="12" class="pb-1">
                    <v-text-field
                      id="auth-email"
                      v-model="email"
                      :disabled="loading"
                      :placeholder="$gettext('Email')"
                      name="email"
                      variant="solo"
                      density="comfortable"
                      type="email"
                      hide-details
                      autocorrect="off"
                      autocapitalize="none"
                      autocomplete="email"
                      class="input-email text-selectable"
                      prepend-inner-icon="mdi-email-outline"
                      @keyup.enter="onRegister"
                    ></v-text-field>
                  </v-col>
                  <v-col cols="12" class="pb-1">
                    <v-text-field
                      id="auth-password"
                      v-model="password"
                      :disabled="loading"
                      :type="showPassword ? 'text' : 'password'"
                      :placeholder="$gettext('Password')"
                      name="new-password"
                      variant="solo"
                      density="comfortable"
                      hide-details
                      autocorrect="off"
                      autocapitalize="none"
                      autocomplete="new-password"
                      class="input-password text-selectable"
                      prepend-inner-icon="mdi-lock"
                      @keyup.enter="onRegister"
                    >
                      <template #append-inner>
                        <p-input-action
                          :icon="showPassword ? 'mdi-eye-off' : 'mdi-eye'"
                          :label="showPassword ? $gettext('Hide Password') : $gettext('Show Password')"
                          @click="showPassword = !showPassword"
                        ></p-input-action>
                      </template>
                    </v-text-field>
                  </v-col>
                  <v-col cols="12" class="pb-1">
                    <v-text-field
                      id="auth-password-confirm"
                      v-model="passwordConfirm"
                      :disabled="loading"
                      :type="showPassword ? 'text' : 'password'"
                      :placeholder="$gettext('Confirm Password')"
                      name="confirm-password"
                      variant="solo"
                      density="comfortable"
                      hide-details
                      autocorrect="off"
                      autocapitalize="none"
                      autocomplete="new-password"
                      class="input-password-confirm text-selectable"
                      prepend-inner-icon="mdi-lock-check"
                      @keyup.enter="onRegister"
                    ></v-text-field>
                  </v-col>
                  <v-col cols="12" class="auth-actions">
                    <div class="action-buttons auth-buttons pb-2 mb-0 d-flex ga-3 align-center justify-center">
                      <v-btn
                        :block="$vuetify.display.xs"
                        color="highlight"
                        variant="outlined"
                        class="action-back opacity-80"
                        @click.stop.prevent="onBack"
                      >
                        {{ $gettext("Back to Sign in") }}
                      </v-btn>
                      <v-btn
                        :disabled="registerDisabled"
                        :block="$vuetify.display.xs"
                        color="highlight"
                        variant="flat"
                        class="action-confirm"
                        @click.stop.prevent="onRegister"
                      >
                        {{ $gettext("Create Account") }}
                        <v-icon :icon="$config.isRtl() ? 'mdi-chevron-left' : 'mdi-chevron-right'" end></v-icon>
                      </v-btn>
                    </div>
                    <div class="auth-links text-center opacity-90 text-caption">
                      {{ passwordHint }}
                    </div>
                  </v-col>
                </v-row>
              </v-card-text>
            </v-card>
          </v-form>
        </v-col>
      </v-row>
      <p-auth-footer></p-auth-footer>
    </v-theme-provider>
  </v-container>
</template>

<script>
import PAuthHeader from "component/auth/header.vue";
import PAuthFooter from "component/auth/footer.vue";
import Settings from "model/settings";
import * as options from "options/options";

export default {
  name: "PPageRegister",
  components: {
    PAuthHeader,
    PAuthFooter,
  },
  data() {
    return {
      loading: false,
      username: "",
      email: "",
      password: "",
      passwordConfirm: "",
      showPassword: false,
      config: this.$config.values,
      wallpaperUri: this.$config.values.wallpaperUri,
      passwordLength: this.$config.values.passwordLength || 8,
      settings: new Settings(this.$config.getSettings()),
      options,
      rtl: this.$config.isRtl(),
    };
  },
  computed: {
    registerDisabled() {
      return (
        this.loading ||
        this.username.trim() === "" ||
        this.password.length < this.passwordLength ||
        this.password !== this.passwordConfirm
      );
    },
    passwordHint() {
      return `${this.$gettext("Minimum password length")}: ${this.passwordLength}`;
    },
  },
  mounted() {
    this.$view.enter(this, this.$refs?.form, 'input[name="username"], input[name="email"], input[name="new-password"]');
  },
  unmounted() {
    this.$view.leave(this);
  },
  methods: {
    wallpaper() {
      if (this.wallpaperUri) {
        return `background-image: url(${this.wallpaperUri});`;
      }

      return "";
    },
    load() {
      const homeRoute = this.$router.resolve({
        name: this.$session.getDefaultRoute(),
      });

      this.$session.followLoginRedirectUrl(homeRoute.href);
    },
    onChangeLanguage() {
      if (!this.settings?.ui?.language || !this.settings.changed("ui", "language")) {
        return;
      }

      // Reload the registration page with the locale query parameter to change the UI language.
      const route = { name: "register", query: { locale: this.settings.ui.language } };
      window.location = this.$router.resolve(route).href;
    },
    onBack() {
      if (this.loading) {
        return;
      }

      this.$router.push({ name: "login" });
    },
    onRegister() {
      const username = this.username.trim();
      const password = this.password;
      const email = this.email.trim();

      if (this.loading || username === "") {
        return;
      }

      if (password.length < this.passwordLength) {
        this.$notify.warn(`${this.$gettext("Minimum password length")}: ${this.passwordLength}`);
        return;
      }

      if (password !== this.passwordConfirm) {
        this.$notify.warn(this.$gettext("Passwords do not match"));
        return;
      }

      this.loading = true;

      this.$api
        .post("register", { username, password, email })
        .then(() => {
          this.$notify.success(this.$gettext("Account created"));
          return this.$session.login(username, password);
        })
        .then(() => {
          this.load();
        })
        .catch(() => {
          this.loading = false;
        });
    },
  },
};
</script>
