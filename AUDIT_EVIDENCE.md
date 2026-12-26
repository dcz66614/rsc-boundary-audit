# Audit Evidence

Method: script-assisted refetch of the shipped tarball, SHA-256 compared
with collection, same classifier re-applied, per-case note after reading
entry/apis/evidence fields. Non-blind; agreement shows reproducibility,
not construct validity. Pilot20 and pooled80 overlap in 4 names (@tamagui/focusable, @radix-ui/react-use-layout-effect, next-themes, next-sanity); excluded32 contained no fetch_error/oversize unknowns.


## pilot20: 20/20 agree

- pcln-popover eligible/A1 agree=True sha_match=True — Refetched tarball SHA matches; entry dist/esm/index.js has no use-client prologue and no react-server condition; reachable dist/esm/PopoverContent/PopoverContent.js, dist/esm/usePopover/usePopover.js bind useCallback, useEffect, useLayoutEffect, useRef from react with component evidence. A1 stands.
- rive-react eligible/A1 agree=True sha_match=True — Refetched tarball SHA matches; entry dist/index.js has no use-client prologue and no react-server condition; reachable dist/index.js bind useCallback, useEffect, useMemo, useRef from react with component evidence. A1 stands.
- @tolgee/react eligible/A1 agree=True sha_match=True — Refetched tarball SHA matches; entry dist/tolgee-react.esm.mjs has no use-client prologue and no react-server condition; reachable dist/tolgee-react.esm.mjs bind createContext, useCallback, useContext, useEffect from react with component evidence. A1 stands.
- rc-tabs eligible/A1 agree=True sha_match=True — Refetched tarball SHA matches; entry es/index.js has no use-client prologue and no react-server condition; reachable es/Tabs.js, es/TabContext.js, es/TabNavList/Wrapper.js bind createContext, useCallback, useContext, useEffect from react with component evidence. A1 stands.
- @ai-sdk/react eligible/A1 agree=True sha_match=True — Refetched tarball SHA matches; entry dist/index.js has no use-client prologue and no react-server condition; reachable dist/index.js bind useCallback, useEffect, useInsertionEffect, useLayoutEffect from react with component evidence. A1 stands.
- @reactflow/node-toolbar eligible/A1 agree=True sha_match=True — Refetched tarball SHA matches; entry dist/esm/index.mjs has no use-client prologue and no react-server condition; reachable dist/esm/index.mjs bind useCallback from react with component evidence. A1 stands.
- @redwoodjs/auth eligible/A1 agree=True sha_match=True — Refetched tarball SHA matches; entry dist/index.js has no use-client prologue and no react-server condition; reachable dist/useAuth.js, dist/AuthContext.js, dist/AuthProvider/AuthProvider.js bind createContext, useCallback, useContext, useEffect from react with component evidence. A1 stands.
- @rc-component/pagination eligible/A1 agree=True sha_match=True — Refetched tarball SHA matches; entry es/index.js has no use-client prologue and no react-server condition; reachable es/Pagination.js, es/Options.js bind useEffect, useMemo, useRef, useState from react with component evidence. A1 stands.
- @twilio-paste/screen-reader-only eligible/B1 agree=True sha_match=True — Entry dist/index.es.js prologue contains 'use client'; boundary present so client APIs behind it are protected. B1 stands.
- next-themes eligible/B1 agree=True sha_match=True — Entry dist/index.mjs prologue contains 'use client'; boundary present so client APIs behind it are protected. B1 stands.
- @radix-ui/react-popper eligible/B1 agree=True sha_match=True — Entry dist/index.mjs prologue contains 'use client'; boundary present so client APIs behind it are protected. B1 stands.
- @paperless/react eligible/B1 agree=True sha_match=True — Entry dist/components.js prologue contains 'use client'; boundary present so client APIs behind it are protected. B1 stands.
- @tamagui/focusable eligible/A2 agree=True sha_match=True — Reachable dist/esm/focusableInputHOC.mjs use useCallback, useEffect, useMemo, useRef with no component evidence and no boundary. A2 (not gate) stands.
- @reach/rect eligible/A2 agree=True sha_match=True — Reachable dist/reach-rect.mjs use useEffect, useRef, useState with no component evidence and no boundary. A2 (not gate) stands.
- @radix-ui/react-use-layout-effect eligible/A2 agree=True sha_match=True — Reachable dist/index.mjs use useLayoutEffect with no component evidence and no boundary. A2 (not gate) stands.
- use-tus eligible/negative agree=True sha_match=True — Entry dist/index.esm.js reachable files bind no frozen client API from react and no boundary needed. Negative stands.
- @amazon-devices/kepler-adid-retriever eligible/negative agree=True sha_match=True — Entry dist/index.js reachable files bind no frozen client API from react and no boundary needed. Negative stands.
- react-onclickoutside eligible/negative agree=True sha_match=True — Entry dist/react-onclickoutside.es.js reachable files bind no frozen client API from react and no boundary needed. Negative stands.
- react-i18next eligible/B2 agree=True sha_match=True — Exports carry a react-server condition distinct from entry dist/es/index.js; protected despite apis ['createContext', 'useCallback', 'useContext'] in default entry. B2 stands.
- next-sanity eligible/B2 agree=True sha_match=True — Exports carry a react-server condition distinct from entry dist/index.js; protected despite apis [] in default entry. B2 stands.

## pooled80: 80/80 agree

- @atlaskit/layering eligible/A1 agree=True sha_match=True — Refetched tarball SHA matches; entry dist/esm/index.js has no use-client prologue and no react-server condition; reachable dist/esm/components/layering.js, dist/esm/hooks/use-close-on-escape-press.js, dist/esm/hooks/use-layering.js bind createContext, useCallback, useContext, useEffect from react with component evidence. A1 stands.
- @channel.io/app-sdk-wam-ui eligible/A1 agree=True sha_match=True — Refetched tarball SHA matches; entry dist/index.js has no use-client prologue and no react-server condition; reachable dist/providers/WamThemeProvider.js, dist/utilities/HeightSynchronizer.js, dist/components/BottomSheet.js bind useEffect, useMemo, useRef, useState from react with component evidence. A1 stands.
- react-virtualized-select eligible/A1 agree=True sha_match=True — Refetched tarball SHA matches; entry dist/commonjs/index.js has no use-client prologue and no react-server condition; reachable dist/commonjs/VirtualizedSelect/VirtualizedSelect.js bind Component from react with component evidence. A1 stands.
- formik eligible/A1 agree=True sha_match=True — Refetched tarball SHA matches; entry dist/formik.esm.js has no use-client prologue and no react-server condition; reachable dist/formik.esm.js bind Component, createContext, useCallback, useContext from react with component evidence. A1 stands.
- qrcode.react eligible/A1 agree=True sha_match=True — Refetched tarball SHA matches; entry lib/esm/index.js has no use-client prologue and no react-server condition; reachable lib/esm/index.js bind useCallback, useEffect, useMemo, useRef from react with component evidence. A1 stands.
- @stenajs-webui/core eligible/A1 agree=True sha_match=True — Refetched tarball SHA matches; entry dist/index.es.js has no use-client prologue and no react-server condition; reachable dist/index.es.js bind createContext, useCallback, useContext, useEffect from react with component evidence. A1 stands.
- victory-legend eligible/A1 agree=True sha_match=True — Refetched tarball SHA matches; entry dist/index.mjs has no use-client prologue and no react-server condition; reachable dist/victory-legend.mjs bind Component from react with component evidence. A1 stands.
- react-use-cart eligible/A1 agree=True sha_match=True — Refetched tarball SHA matches; entry dist/react-use-cart.esm.js has no use-client prologue and no react-server condition; reachable dist/react-use-cart.esm.js bind createContext, useContext, useEffect, useReducer from react with component evidence. A1 stands.
- react-zxing eligible/A1 agree=True sha_match=True — Refetched tarball SHA matches; entry lib/esm/index.js has no use-client prologue and no react-server condition; reachable lib/esm/useZxing.js, lib/esm/useBarcodeDetector.js, lib/esm/useTorch.js bind useCallback, useEffect, useMemo, useRef from react with component evidence. A1 stands.
- @graphysdk/react-renderer eligible/A1 agree=True sha_match=True — Refetched tarball SHA matches; entry dist/index.mjs has no use-client prologue and no react-server condition; reachable dist/index.mjs, dist/history-chords-a_5DVFxZ.js bind Component, createContext, useCallback, useContext from react with component evidence. A1 stands.
- @multiplatform.one/table-primitives eligible/A1 agree=True sha_match=True — Refetched tarball SHA matches; entry dist/esm/index.mjs has no use-client prologue and no react-server condition; reachable dist/esm/index.mjs, dist/esm/tableCellContext.mjs bind createContext, useContext from react with component evidence. A1 stands.
- use-query-params eligible/A1 agree=True sha_match=True — Refetched tarball SHA matches; entry dist/index.js has no use-client prologue and no react-server condition; reachable dist/useQueryParam.js, dist/useQueryParams.js, dist/QueryParamProvider.js bind createContext, useCallback, useContext, useEffect from react with component evidence. A1 stands.
- @wix/services-manager-react eligible/A1 agree=True sha_match=True — Refetched tarball SHA matches; entry build/index.js has no use-client prologue and no react-server condition; reachable build/index.js bind useContext, useEffect, useState from react with component evidence. A1 stands.
- @elliemae/ds-transition eligible/A1 agree=True sha_match=True — Refetched tarball SHA matches; entry dist/esm/index.js has no use-client prologue and no react-server condition; reachable dist/esm/collapse/DSCollapse.js, dist/esm/collapse/useOnElementResize.js bind useCallback, useEffect, useMemo, useRef from react with component evidence. A1 stands.
- react-div-100vh eligible/A1 agree=True sha_match=True — Refetched tarball SHA matches; entry dist/esm/index.js has no use-client prologue and no react-server condition; reachable dist/esm/index.js bind useEffect, useState from react with component evidence. A1 stands.
- react-measure eligible/A1 agree=True sha_match=True — Refetched tarball SHA matches; entry dist/index.esm.js has no use-client prologue and no react-server condition; reachable dist/index.esm.js bind Component from react with component evidence. A1 stands.
- @remotion/sdk eligible/A1 agree=True sha_match=True — Refetched tarball SHA matches; entry dist/esm/index.mjs has no use-client prologue and no react-server condition; reachable dist/esm/index.mjs bind useCallback, useContext, useEffect, useLayoutEffect from react with component evidence. A1 stands.
- react-modal eligible/A1 agree=True sha_match=True — Refetched tarball SHA matches; entry lib/index.js has no use-client prologue and no react-server condition; reachable lib/components/Modal.js, lib/components/ModalPortal.js bind Component from react with component evidence. A1 stands.
- @uselessdev/datepicker eligible/A1 agree=True sha_match=True — Refetched tarball SHA matches; entry dist/uselessdev-datepicker.esm.js has no use-client prologue and no react-server condition; reachable dist/uselessdev-datepicker.esm.js bind createContext, useContext, useEffect, useMemo from react with component evidence. A1 stands.
- @tamagui/slider eligible/A1 agree=True sha_match=True — Refetched tarball SHA matches; entry dist/esm/index.mjs has no use-client prologue and no react-server condition; reachable dist/esm/SliderImpl.mjs, dist/esm/Slider.mjs, dist/esm/SliderResponder.mjs bind useCallback, useEffect, useRef, useState from react with component evidence. A1 stands.
- stream-chat-react eligible/A1 agree=True sha_match=True — Refetched tarball SHA matches; entry dist/es/index.mjs has no use-client prologue and no react-server condition; reachable dist/es/context/AttachmentContext.mjs, dist/es/context/AttachmentSelectorContext.mjs, dist/es/context/ChannelListContext.mjs bind createContext, useCallback, useContext, useEffect from react with component evidence. A1 stands.
- rc-upload eligible/A1 agree=True sha_match=True — Refetched tarball SHA matches; entry es/index.js has no use-client prologue and no react-server condition; reachable es/Upload.js, es/AjaxUploader.js bind Component from react with component evidence. A1 stands.
- telegram-native-ui eligible/A1 agree=True sha_match=True — Refetched tarball SHA matches; entry dist/index.js has no use-client prologue and no react-server condition; reachable dist/components/util.js bind useLayoutEffect from react with component evidence. A1 stands.
- react-plaid-link eligible/A1 agree=True sha_match=True — Refetched tarball SHA matches; entry dist/index.esm.js has no use-client prologue and no react-server condition; reachable dist/index.esm.js bind useEffect, useMemo, useRef, useState from react with component evidence. A1 stands.
- @burdenoff/microfe-i18n eligible/A1 agree=True sha_match=True — Refetched tarball SHA matches; entry dist/i18n.js has no use-client prologue and no react-server condition; reachable dist/i18n/providers/I18nProvider.js, dist/i18n/I18nRoot.js, dist/i18n/pages/LanguagesListPage.js bind createContext, useCallback, useContext, useEffect from react with component evidence. A1 stands.
- @tamagui/checkbox eligible/A1 agree=True sha_match=True — Refetched tarball SHA matches; entry dist/esm/index.mjs has no use-client prologue and no react-server condition; reachable dist/esm/Checkbox.mjs bind createContext, useContext, useMemo from react with component evidence. A1 stands.
- @stripe/react-stripe-js eligible/A1 agree=True sha_match=True — Refetched tarball SHA matches; entry dist/react-stripe.esm.mjs has no use-client prologue and no react-server condition; reachable dist/react-stripe.esm.mjs bind createContext, useContext, useEffect, useLayoutEffect from react with component evidence. A1 stands.
- @rpldy/upload-button eligible/A1 agree=True sha_match=True — Refetched tarball SHA matches; entry lib/esm/index.js has no use-client prologue and no react-server condition; reachable lib/esm/asUploadButton.js bind useCallback, useLayoutEffect, useRef from react with component evidence. A1 stands.
- @blocknote/react eligible/A1 agree=True sha_match=True — Refetched tarball SHA matches; entry dist/blocknote-react.js has no use-client prologue and no react-server condition; reachable dist/blocknote-react.js, dist/ri-DWaPKYKt.js, dist/useCreateBlockNote-DEnL9cR-.js bind createContext, useCallback, useContext, useEffect from react with component evidence. A1 stands.
- @remotion/canvas-capture eligible/A1 agree=True sha_match=True — Refetched tarball SHA matches; entry dist/esm/index.mjs has no use-client prologue and no react-server condition; reachable dist/esm/index.mjs bind useCallback, useEffect, useImperativeHandle, useMemo from react with component evidence. A1 stands.
- @telegraph/menu eligible/A1 agree=True sha_match=True — Refetched tarball SHA matches; entry dist/esm/index.mjs has no use-client prologue and no react-server condition; reachable dist/esm/index.mjs bind createContext, useCallback, useContext, useEffect from react with component evidence. A1 stands.
- @electron-forge/multi-logger eligible/A1 agree=True sha_match=True — Refetched tarball SHA matches; entry dist/index.js has no use-client prologue and no react-server condition; reachable dist/ink/App.js bind useEffect, useReducer, useRef, useState from react with component evidence. A1 stands.
- @radix-ui/react-focus-guards eligible/B1 agree=True sha_match=True — Entry dist/index.mjs prologue contains 'use client'; boundary present. B1 stands.
- @chakra-ui/react-use-latest-ref eligible/B1 agree=True sha_match=True — Entry dist/index.mjs prologue contains 'use client'; boundary present. B1 stands.
- react-toastify eligible/B1 agree=True sha_match=True — Entry dist/index.mjs prologue contains 'use client'; boundary present. B1 stands.
- @radix-ui/react-tooltip eligible/B1 agree=True sha_match=True — Entry dist/index.mjs prologue contains 'use client'; boundary present. B1 stands.
- @radix-ui/react-toast eligible/B1 agree=True sha_match=True — Entry dist/index.mjs prologue contains 'use client'; boundary present. B1 stands.
- next-themes eligible/B1 agree=True sha_match=True — Entry dist/index.mjs prologue contains 'use client'; boundary present. B1 stands.
- react-breadcrumbs eligible/B1 agree=True sha_match=True — Entry dist/index.js prologue contains 'use client'; boundary present. B1 stands.
- react-hot-toast eligible/B1 agree=True sha_match=True — Entry dist/index.mjs prologue contains 'use client'; boundary present. B1 stands.
- @radix-ui/react-popover eligible/B1 agree=True sha_match=True — Entry dist/index.mjs prologue contains 'use client'; boundary present. B1 stands.
- uifork eligible/B1 agree=True sha_match=True — Entry dist/index.mjs prologue contains 'use client'; boundary present. B1 stands.
- @chakra-ui/react-use-callback-ref eligible/B1 agree=True sha_match=True — Entry dist/index.mjs prologue contains 'use client'; boundary present. B1 stands.
- @chakra-ui/avatar eligible/B1 agree=True sha_match=True — Entry dist/index.mjs prologue contains 'use client'; boundary present. B1 stands.
- @chakra-ui/stepper eligible/B1 agree=True sha_match=True — Entry dist/index.mjs prologue contains 'use client'; boundary present. B1 stands.
- @radix-ui/react-visually-hidden eligible/B1 agree=True sha_match=True — Entry dist/index.mjs prologue contains 'use client'; boundary present. B1 stands.
- rich-textarea eligible/B1 agree=True sha_match=True — Entry lib/index.js prologue contains 'use client'; boundary present. B1 stands.
- @clerk/mosaic eligible/B1 agree=True sha_match=True — Entry dist/index.js prologue contains 'use client'; boundary present. B1 stands.
- @radix-ui/react-use-layout-effect eligible/A2 agree=True sha_match=True — Reachable dist/index.mjs use useLayoutEffect with no component evidence and no boundary. A2 stands.
- redux-form-material-ui eligible/A2 agree=True sha_match=True — Reachable lib/createComponent.js use Component with no component evidence and no boundary. A2 stands.
- @tamagui/focusable eligible/A2 agree=True sha_match=True — Reachable dist/esm/focusableInputHOC.mjs use useCallback, useEffect, useMemo, useRef with no component evidence and no boundary. A2 stands.
- @bmunozg/react-image-area eligible/A2 agree=True sha_match=True — Reachable dist/index.es.js use useEffect, useRef, useState with no component evidence and no boundary. A2 stands.
- react-window-infinite-loader eligible/A2 agree=True sha_match=True — Reachable dist/react-window-infinite-loader.js use useCallback, useState with no component evidence and no boundary. A2 stands.
- use-previous eligible/A2 agree=True sha_match=True — Reachable dist/use-previous.esm.js use useRef with no component evidence and no boundary. A2 stands.
- use-editable eligible/A2 agree=True sha_match=True — Reachable dist/use-editable.es.js use useLayoutEffect, useMemo, useState with no component evidence and no boundary. A2 stands.
- powerbi-report-component eligible/A2 agree=True sha_match=True — Reachable lib/hooks/useReport.js use useState with no component evidence and no boundary. A2 stands.
- use-device-pixel-ratio eligible/A2 agree=True sha_match=True — Reachable dist/index.js use useSyncExternalStore with no component evidence and no boundary. A2 stands.
- @tanstack/ai-react eligible/A2 agree=True sha_match=True — Reachable dist/esm/use-chat.js, dist/esm/use-byok.js, dist/esm/use-realtime-chat.js, dist/esm/use-mcp-app-bridge.js, dist/esm/use-gen-ui.js, dist/esm/use-web-mcp-tools.js, dist/esm/use-generation.js, dist/esm/use-generate-video.js, dist/esm/use-audio-recorder.js use useCallback, useEffect, useMemo, useRef, useState, useSyncExternalStore with no component evidence and no boundary. A2 stands.
- react-media eligible/A2 agree=True sha_match=True — Reachable esm/react-media.js use Component with no component evidence and no boundary. A2 stands.
- @datadog/browser-rum-nextjs eligible/A2 agree=True sha_match=True — Reachable esm/domain/nextJSRouter/datadogPagesRouter.mjs use useRef with no component evidence and no boundary. A2 stands.
- @opensaas/stack-ui eligible/negative agree=True sha_match=True — Entry dist/index.js reachable files bind no frozen client API from react. Negative stands.
- @node9/proxy eligible/negative agree=True sha_match=True — Entry dist/index.mjs reachable files bind no frozen client API from react. Negative stands.
- @backstage/plugin-permission-react eligible/negative agree=True sha_match=True — Entry dist/index.esm.js reachable files bind no frozen client API from react. Negative stands.
- @pdftron/webviewer-video eligible/negative agree=True sha_match=True — Entry dist/main.js reachable files bind no frozen client API from react. Negative stands.
- simpler-state eligible/negative agree=True sha_match=True — Entry es/index.js reachable files bind no frozen client API from react. Negative stands.
- @react-stately/numberfield eligible/negative agree=True sha_match=True — Entry dist/import.mjs reachable files bind no frozen client API from react. Negative stands.
- @commercetools-uikit/stamp eligible/negative agree=True sha_match=True — Entry dist/commercetools-uikit-stamp.esm.js reachable files bind no frozen client API from react. Negative stands.
- @emotion-icons/heroicons-solid eligible/negative agree=True sha_match=True — Entry index.esm.js reachable files bind no frozen client API from react. Negative stands.
- @axinom/mosaic-managed-workflow-integration eligible/negative agree=True sha_match=True — Entry dist/esm/index.js reachable files bind no frozen client API from react. Negative stands.
- boopface eligible/negative agree=True sha_match=True — Entry boopface.js reachable files bind no frozen client API from react. Negative stands.
- formula-one eligible/negative agree=True sha_match=True — Entry dist/index.js reachable files bind no frozen client API from react. Negative stands.
- @monaco-editor/react eligible/negative agree=True sha_match=True — Entry dist/index.mjs reachable files bind no frozen client API from react. Negative stands.
- react-redux eligible/B2 agree=True sha_match=True — Exports carry a react-server condition distinct from entry dist/react-redux.mjs. B2 stands.
- safe-mdx eligible/B2 agree=True sha_match=True — Exports carry a react-server condition distinct from entry dist/safe-mdx.js. B2 stands.
- @sanity/react-loader eligible/B2 agree=True sha_match=True — Exports carry a react-server condition distinct from entry dist/index.js. B2 stands.
- next-sanity eligible/B2 agree=True sha_match=True — Exports carry a react-server condition distinct from entry dist/index.js. B2 stands.
- @optimizely/react-sdk eligible/B2 agree=True sha_match=True — Exports carry a react-server condition distinct from entry dist/react-sdk.es.min.mjs. B2 stands.
- @tanstack/react-start-rsc eligible/B2 agree=True sha_match=True — Exports carry a react-server condition distinct from entry dist/esm/index.js. B2 stands.
- next-intl eligible/B2 agree=True sha_match=True — Exports carry a react-server condition distinct from entry dist/esm/production/index.react-client.js. B2 stands.
- @tanstack/react-start eligible/B2 agree=True sha_match=True — Exports carry a react-server condition distinct from entry dist/esm/index.js. B2 stands.

## excluded32: 32/32 agree

- @react-types/shared no_js_entry/None agree=True sha_match=True — Bucket no_js_entry reproduced on refetch (entry index.js); exclusion stands.
- react-native-drawer-layout non_runtime_or_tooling/None agree=True sha_match=True — Bucket non_runtime_or_tooling reproduced on refetch (entry None); exclusion stands.
- react-use-websocket no_react_dependency/None agree=True sha_match=True — Bucket no_react_dependency reproduced on refetch (entry None); exclusion stands.
- storybook-addon-code-editor non_runtime_or_tooling/None agree=True sha_match=True — Bucket non_runtime_or_tooling reproduced on refetch (entry None); exclusion stands.
- @nocobase/plugin-workflow-request no_react_dependency/None agree=True sha_match=True — Bucket no_react_dependency reproduced on refetch (entry None); exclusion stands.
- @likec4/mcp no_react_dependency/None agree=True sha_match=True — Bucket no_react_dependency reproduced on refetch (entry None); exclusion stands.
- @hexclave/js no_react_dependency/None agree=True sha_match=True — Bucket no_react_dependency reproduced on refetch (entry None); exclusion stands.
- @wistia/elements no_react_dependency/None agree=True sha_match=True — Bucket no_react_dependency reproduced on refetch (entry None); exclusion stands.
- jest-launchdarkly-mock non_runtime_or_tooling/None agree=True sha_match=True — Bucket non_runtime_or_tooling reproduced on refetch (entry None); exclusion stands.
- @deepseek-ai/dsh-message-quotes no_react_dependency/None agree=True sha_match=True — Bucket no_react_dependency reproduced on refetch (entry None); exclusion stands.
- @lincyaw/addon-content no_js_entry/None agree=True sha_match=True — Bucket no_js_entry reproduced on refetch (entry index.js); exclusion stands.
- react-native-pdf-jsi non_runtime_or_tooling/None agree=True sha_match=True — Bucket non_runtime_or_tooling reproduced on refetch (entry None); exclusion stands.
- @yaos-git/run-tui no_react_dependency/None agree=True sha_match=True — Bucket no_react_dependency reproduced on refetch (entry None); exclusion stands.
- @liam-hq/cli no_js_entry/None agree=True sha_match=True — Bucket no_js_entry reproduced on refetch (entry index.js); exclusion stands.
- react-native-portalize non_runtime_or_tooling/None agree=True sha_match=True — Bucket non_runtime_or_tooling reproduced on refetch (entry None); exclusion stands.
- @jsamr/react-native-li non_runtime_or_tooling/None agree=True sha_match=True — Bucket non_runtime_or_tooling reproduced on refetch (entry None); exclusion stands.
- create-storybook non_runtime_or_tooling/None agree=True sha_match=True — Bucket non_runtime_or_tooling reproduced on refetch (entry None); exclusion stands.
- react-native-tab-view non_runtime_or_tooling/None agree=True sha_match=True — Bucket non_runtime_or_tooling reproduced on refetch (entry None); exclusion stands.
- strapi-plugin-documentation deprecated_or_no_stable/None agree=True sha_match=True — Bucket deprecated_or_no_stable reproduced on refetch (entry None); exclusion stands.
- add-to-calendar-button-react deprecated_or_no_stable/None agree=True sha_match=True — Bucket deprecated_or_no_stable reproduced on refetch (entry None); exclusion stands.
- @crossmint/client-sdk-react-native-ui non_runtime_or_tooling/None agree=True sha_match=True — Bucket non_runtime_or_tooling reproduced on refetch (entry None); exclusion stands.
- @huaqiu/dsh-huaqiu-about no_react_dependency/None agree=True sha_match=True — Bucket no_react_dependency reproduced on refetch (entry None); exclusion stands.
- @elaraai/e3-ui-components no_js_entry/None agree=True sha_match=True — Bucket no_js_entry reproduced on refetch (entry dist/index.js); exclusion stands.
- rmc-nuka-carousel no_react_dependency/None agree=True sha_match=True — Bucket no_react_dependency reproduced on refetch (entry None); exclusion stands.
- react-native-keychain non_runtime_or_tooling/None agree=True sha_match=True — Bucket non_runtime_or_tooling reproduced on refetch (entry None); exclusion stands.
- remix-utils no_js_entry/None agree=True sha_match=True — Bucket no_js_entry reproduced on refetch (entry index.js); exclusion stands.
- react-linkify no_react_dependency/None agree=True sha_match=True — Bucket no_react_dependency reproduced on refetch (entry None); exclusion stands.
- enzyme-to-json no_react_dependency/None agree=True sha_match=True — Bucket no_react_dependency reproduced on refetch (entry None); exclusion stands.
- @tailwindcss/typography no_react_dependency/None agree=True sha_match=True — Bucket no_react_dependency reproduced on refetch (entry None); exclusion stands.
- jiti no_react_dependency/None agree=True sha_match=True — Bucket no_react_dependency reproduced on refetch (entry None); exclusion stands.
- anyproxy no_react_dependency/None agree=True sha_match=True — Bucket no_react_dependency reproduced on refetch (entry None); exclusion stands.
- @openagt/scheduled-agents no_react_dependency/None agree=True sha_match=True — Bucket no_react_dependency reproduced on refetch (entry None); exclusion stands.
