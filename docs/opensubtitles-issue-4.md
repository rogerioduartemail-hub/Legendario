## Summary

`search_subtitles` on the hosted server (`https://mcp.opensubtitles.com`) returns an error instead of results whenever the OpenSubtitles API returns a subtitle whose `feature_details.year` is `null`. This happens for recent TV episodes, so the tool currently cannot be used for current seasons.

## Steps to reproduce

Call `search_subtitles` with:

```json
{"query": "Chicago Fire", "season_number": 14, "episode_number": 1, "languages": "en,pt-BR,pt-PT"}
```

or

```json
{"parent_imdb_id": 2261391, "season_number": 14, "episode_number": 1, "languages": "pt-PT"}
```

**Actual result**

```
Error: Invalid parameters: data.0.attributes.feature_details.year: Expected number, received null, data.1.attributes.feature_details.year: Expected number, received null, … (one entry per result)
```

**Expected result**

The subtitles are listed. The website shows them, so the data exists; only the year is missing.

For comparison, `{"query": "Chicago Fire", "season_number": 13, "episode_number": 5}` works (its `year` is 2024). An unknown `moviehash` correctly returns 0 results.

## Cause

In `src/api-client.ts`, the response is validated with `SearchResponseSchema.parse(response.data)`, and `SubtitleAttributesSchema.feature_details.year` is `z.number().optional()`. That accepts a missing value but not `null`, so a single incomplete record makes the whole search fail.

Other fields that have the same pattern and could fail in the same way:

- `feature_details.imdb_id` and `feature_details.feature_id`: `z.number().optional()`
- `feature_details.title`, `movie_name` and `feature_type`: `z.string().optional()`
- `release` and `upload_date`: `z.string().optional()`
- `files[].file_name`: `z.string()`

## Suggested fix

- Accept `null` for these fields with `.nullish()`, or with `.nullable().optional()` plus the existing defaults.
- Alternatively, use `safeParse` or skip invalid records, so that one incomplete record does not hide every other result.

The formatter in `search-subtitles` already copes with a missing year (`feature_details?.year || 0`), so no other change should be needed.

## Related: `/message` framing and the `/json` workaround

We also hit the double chunk framing on `/message`: a claude.ai custom connector cannot connect to `https://mcp.opensubtitles.com/message`. That problem is already described and fixed in #3, so this issue does not repeat it.

One note on #3: it removes `/json`. Clients that use `/json` today as the workaround, such as claude.ai custom connectors, will stop working when #3 is deployed. Keeping `/json` as an alias for a while, or announcing the switch to `/mcp` or `/message`, would avoid breaking them.

## Environment

- Hosted server `https://mcp.opensubtitles.com`, used through `/json` as a claude.ai custom connector, November 2026.
- The same schema is in `@opensubtitles/mcp-server@1.5.0` on npm.

Thank you for providing the MCP server. Apart from this, search and download work well, including `moviehash` matching and the `Api-Key` request header.
