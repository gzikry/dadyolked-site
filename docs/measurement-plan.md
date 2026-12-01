# DadYolked Site Measurement Plan

dadyolked.com loads Google Analytics 4 on every HTML page. The measurement ID is `G-6KPQ2FWWSL`. Google LLC processes that website measurement. The privacy policy at `/privacy/` describes what the tag collects and what it does not.

This is website measurement only. It is separate from Firebase Crashlytics in the iOS app. Do not add a second analytics vendor.

## Current implementation

### Google Analytics 4

Each HTML page includes the gtag loader once:

```html
<script async src="https://www.googletagmanager.com/gtag/js?id=G-6KPQ2FWWSL"></script>
```

The inline config on the same page sets:

- `anonymize_ip: true` (GA4 already anonymizes IP; the flag is set here as well)
- `allow_google_signals: false`
- `allow_ad_personalization_signals: false`

Those two flags configure this site’s tag. They are not a claim about the property-level Google Signals admin toggle.

`assets/ga-events.js` is loaded once per page and does not call `gtag('config')`, so it does not add a second pageview. There is no second analytics vendor and no advertising tag.

### Content Security Policy

The meta CSP on every HTML page allows the tag’s hosts and nothing broader:

- `script-src` includes `https://www.googletagmanager.com`
- `img-src` includes `https://www.google-analytics.com` and `https://www.googletagmanager.com`
- `connect-src` includes `https://*.google-analytics.com`, `https://*.analytics.google.com`, and `https://www.googletagmanager.com`

`_headers` does not set a CSP. GitHub Pages does not apply that file as a response header. The meta tag is what the browser enforces.

### App Store campaign links

Clickable App Store links use:

```text
https://apps.apple.com/us/app/dadyolked/id6773113095?ct=site_<page_slug>_<link_number>&mt=8
```

Examples:

```text
site_home_1
site_tools_2
site_private_baby_tracker_app_1
site_tools_wake_window_calculator_2
```

These preserve the canonical app ID while making campaigns distinguishable in Apple reporting surfaces that honor `ct` campaign tokens. The campaign query is not sent to Google Analytics 4.

### `app_store_click`

Clickable App Store anchors include:

```html
data-analytics-event="app_store_click"
data-analytics-context="<page_slug>_<link_number>"
```

`assets/ga-events.js` listens for clicks on those anchors and calls:

```js
gtag('event', 'app_store_click', {
  link_context: '<data-analytics-context>',
  transport_type: 'beacon'
});
```

`link_context` is copied only when the attribute is a short slug of letters, digits, and underscores (for example `tools_1`, `support_2`, `home_nav`). The listener does not send the destination URL, the link title, the query string, or any text the visitor typed.

Homepage slots are upgraded by `assets/app-store.js`, which copies the same attributes onto the real link. The click listener reads the attributes after that upgrade. It does not read tool fields.

`print_template` and `tool_calculate` are not implemented. Do not add them unless the event can be fired with a static tool or page id and with no user-entered value.

## What must not be sent

Do not send names, email addresses, phone numbers, addresses, worksheet or tool inputs (dates, weights, volumes, symptoms, appointment text, baby names), payment data, or free-text form fields in any event parameter or in `page_title`.

Do not send iOS, Firebase, or App Store identifiers as analytics parameters. Do not set `user_id`. Do not turn on user-provided data collection.

Leave `page_title` as the static `document.title` already in the HTML.

## Retention

As read for this property on December 1, 2026: event data is kept for 2 months, and user-level data is kept for 14 months. New activity resets the user-data retention clock. Do not change those settings from this repo.

## Verification

- Measurement ID `G-6KPQ2FWWSL` is in every HTML file, once as the gtag loader URL.
- No second analytics vendor remains in the tree.
- Privacy copy at `/privacy/`, the homepage, and `/support/` discloses Google Analytics 4.
- Tool copy still says typed values are not saved or uploaded, and it does not describe the page as free of measurement.
- DadYolked App Store CTAs still use `https://apps.apple.com/us/app/dadyolked/id6773113095`.
