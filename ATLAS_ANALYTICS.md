# Harness Atlas analytics

The existing self-hosted Umami website ID is reused. No extra analytics service or visitor identity is introduced. Existing session replay/heatmap configuration is unchanged. The tracker now also sends performance measurements supported by this installed Umami script.

## Events

| Event | Meaning / properties |
| --- | --- |
| atlas_open | Atlas visit, initial section and entry route |
| atlas_section_view | Distinct tab change, section |
| atlas_harness_view / atlas_model_view | Harness/model opened, stable ID |
| atlas_cross_link | Followed a harness/model relationship, target type and ID |
| atlas_filter / atlas_search | Filter selection or debounced search; search text is excluded, only query presence, length and result count |
| atlas_filter_reset | Reset overview filters |
| atlas_shortlist | Add/remove/clear comparison selection, harness and count |
| atlas_matrix_detail / atlas_matrix_page | Expanded a capability cell or paged through features |
| atlas_export / atlas_print | CSV/JSON export requested or print dialog requested (does not prove saved PDF) |
| atlas_source_click / atlas_outbound_click | Followed evidence or another external link; host and path, no query |
| atlas_site_click | Continued from the Atlas to another site page |
| atlas_scroll_depth | Reached 25/50/75/100% of an active tab; once per threshold per tab per page load |
| atlas_engaged | 30/90 seconds with the page visible; not a claim of active reading |
| atlas_promotion_view / atlas_entry_click | Atlas feature seen or Atlas link clicked elsewhere, placement and target |
| site_navigation / site_scroll_depth / site_engaged | Header/footer navigation, depth and visible time elsewhere |

All custom events include the originating page. Campaign parameters present on the entry URL are attached to custom events on that page. Normal Umami sessions/journeys connect subsequent pages; no additional campaign persistence cookie is added. Existing annotated conversion links keep their original events and are not double-counted by the generic click handler.

Do Not Track and the existing umami.disabled local-storage opt-out are honoured. Non-production hosts do not send custom events. Queues are bounded and analytics errors do not interrupt the report. URL queries are stripped except the five standard UTM keys, each capped at 100 characters; referrer queries are stripped entirely. Raw searches and budget input amounts are not sent.

## Social campaign links

Facebook:
https://relayhall.com/reports/harness-atlas/?utm_source=facebook&utm_medium=social&utm_campaign=harness_atlas_launch&utm_content=launch_post#overview

LinkedIn:
https://relayhall.com/reports/harness-atlas/?utm_source=linkedin&utm_medium=social&utm_campaign=harness_atlas_launch&utm_content=launch_post#overview

Use a different utm_content for an article, a follow-up post or a different image. Query parameters must precede the #overview fragment.

## Reading the dashboard

In the RelayHall website's Umami Events view, filter names by atlas_. Inspect event properties to break down section, harness/model ID, matrix feature, placement and campaign. Use UTM insights to compare Facebook and LinkedIn. Suggested funnel: atlas_open → atlas_harness_view → atlas_shortlist → atlas_export. Suggested content journey: atlas_section_view → atlas_model_view → atlas_source_click. Funnels are analysis suggestions, not dashboards created by this change. Exports, evidence clicks and 30-second engagement are useful goals. Replays/heatmaps remain subject to the existing sampling and Umami instance capabilities.

Official references:
https://docs.umami.is/docs/tracker-functions
https://docs.umami.is/docs/track-events
https://docs.umami.is/docs/utm

## Verification

Browser tests run the installed Umami tracker against a preview served under the production hostname, with analytics requests intercepted. They validate pageview UTM attribution, section/profile/model/filter/search/matrix/shortlist/export events, promotion visibility and clicks, private input/query exclusion, Do Not Track, and absence of duplicate Atlas open events or JavaScript errors. Test traffic is not sent to the production analytics database.
