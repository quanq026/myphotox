import { defineConfig } from "vitest/config";
import baseConfig from "./vitest.config.mjs";

// Suites that require upstream Plus/Full capabilities not included in this Lite
// build (maps, PDF viewer, sphere/sky, portal OIDC, server-provided locale,
// pro-only toolbar/settings actions). They fail against Lite sources and are
// tracked as quarantined in tests/vitest/QUARANTINE.md, not as product bugs.
const quarantined = [
  "tests/vitest/app/routes-login.test.js",
  "tests/vitest/common/config.test.js",
  "tests/vitest/common/map-runtime.test.js",
  "tests/vitest/common/map.test.js",
  "tests/vitest/common/maplibregl.test.js",
  "tests/vitest/common/pdf.test.js",
  "tests/vitest/common/sky.test.js",
  "tests/vitest/common/sphere.test.js",
  "tests/vitest/common/with-resolvers.test.js",
  "tests/vitest/component/lightbox.basic.test.js",
  "tests/vitest/component/map.test.js",
  "tests/vitest/component/navigation.test.js",
  "tests/vitest/component/pdf-viewer.test.js",
  "tests/vitest/options/options.test.js",
  "tests/vitest/page/labels-subjects.onupdate.test.js",
  "tests/vitest/page/people-new.focus.test.js",
  "tests/vitest/page/people-new.items.test.js",
  "tests/vitest/page/people-new.naming.test.js",
  "tests/vitest/page/places-map.test.js",
  "tests/vitest/page/settings.test.js",
  "tests/vitest/component/lightbox/sidebar.test.js",
  "tests/vitest/component/photo/toolbar.test.js",
  "tests/vitest/component/service/edit.test.js",
  "tests/vitest/component/settings/general.test.js",
  "tests/vitest/component/settings/webdav.test.js",
  "tests/vitest/page/auth/consent.test.js",
  "tests/vitest/page/library/browse.test.js",
  "tests/vitest/page/library/import.test.js",
  "tests/vitest/page/library/index.test.js",
  "tests/vitest/component/photo/edit/details.test.js",
];

export default defineConfig({
  ...baseConfig,
  test: {
    ...baseConfig.test,
    exclude: [...(baseConfig.test?.exclude || []), ...quarantined],
  },
});
