/* The worker keeps Python startup and scoring off the UI thread. No user data leaves it. */
let runtime;
async function initialize() {
  importScripts("https://cdn.jsdelivr.net/pyodide/v0.27.7/full/pyodide.js");
  const py = await loadPyodide({
    indexURL: "https://cdn.jsdelivr.net/pyodide/v0.27.7/full/",
  });
  const [bundle, manifest] = await Promise.all([
    fetch("engines.zip").then((r) => {
      if (!r.ok) throw Error("Engine bundle unavailable");
      return r.arrayBuffer();
    }),
    fetch("manifest.json").then((r) => {
      if (!r.ok) throw Error("Engine manifest unavailable");
      return r.json();
    }),
  ]);
  const hash = Array.from(
    new Uint8Array(await crypto.subtle.digest("SHA-256", bundle)),
  )
    .map((x) => x.toString(16).padStart(2, "0"))
    .join("");
  if (hash !== manifest.sha256)
    throw Error("Engine bundle integrity check failed. Reload this page.");
  py.unpackArchive(new Uint8Array(bundle), "zip", { extractDir: "/clarent" });
  await py.runPythonAsync(
    "import sys\nsys.path.insert(0, '/clarent/docs/playground')\nfrom bridge import dispatch",
  );
  return { py, manifest };
}
let queue = Promise.resolve();
async function handle({ data: { id, request } }) {
  try {
    if (!runtime) runtime = initialize();
    const { py, manifest } = await runtime;
    if (request.method === "init") {
      self.postMessage({ id, result: manifest });
      return;
    }
    py.globals.set("request_json", JSON.stringify(request));
    const result = JSON.parse(
      await py.runPythonAsync("dispatch(request_json)"),
    );
    self.postMessage({ id, result });
  } catch (error) {
    self.postMessage({ id, error: String(error.message || error) });
  }
}
// Pyodide has a single interpreter. Serialize even when users switch methods
// or language while a request is still in flight.
self.onmessage = (event) => {
  queue = queue.then(() => handle(event));
};
