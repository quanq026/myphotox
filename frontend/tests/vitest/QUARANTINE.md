# Vitest quarantine list

The full upstream Vitest suite (`npm --workspace=frontend test`) contains 30 test
files (147 assertions) that exercise PhotoPrism Plus/Full-only capabilities which
are not present in this Lite build:

- MapLibre/map/Sky/Sphere runtime (`common/map*`, `common/sky`, `common/sphere`,
  `component/map*`, `page/places-map*`, `page/people-new*`, `page/labels-subjects*`)
- PDF viewer (`common/pdf`, `component/pdf-viewer`, lightbox PDF sections)
- Portal/OIDC and server-provided locale (`app/routes-login`, `common/config`,
  `page/auth/consent`, `options/options`)
- Pro-only toolbar/settings/service edit actions (`component/photo/toolbar`,
  `component/settings/*`, `component/service/edit`, `component/photo/edit/details`,
  `component/navigation`, `component/lightbox/sidebar`, `page/settings`,
  `page/library/*`, `common/with-resolvers`)

These suites were already failing before the QA fixes and are unrelated to the
Lite product paths. CI runs `npm --workspace=frontend run test:ci`, which uses
`frontend/vitest.ci.config.mjs` to exclude only these 30 files. Everything else
in `tests/vitest/**` must pass. Re-evaluate this list when syncing upstream
Lite/Plus source splits.
