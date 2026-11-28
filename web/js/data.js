// Loads config.json, texts.de.json, data/stops.json, data/summary.json and picks the view.
// Owner: B (Map) · Tasks: M2, M4 (see BUILD.md)
//
// TODO
//   - fall back to data/stops.sample.json while the real file does not exist
//   - read ?stop=ID and ?view=map|lines, default view: map
//   - classify(depth) with thresholds from config.json
