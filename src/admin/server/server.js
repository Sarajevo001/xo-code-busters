import express from 'express';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const directory = path.dirname(fileURLToPath(import.meta.url));
const app = express();
const port = Number(process.env.ADMIN_PORT || 3001);
const host = process.env.ADMIN_HOST || "127.0.0.1";
app.disable("x-powered-by");
app.get("/api/health", (_req, res) => res.json({ status: "ok", service: "admin" }));
// Only explicitly listed mock resources are public; management APIs remain unavailable.
for (const [route, file] of [["/", "index.html"], ["/app.js", "app.js"], ["/styles.css", "styles.css"]]) {
  app.get(route, (_req, res) => res.sendFile(path.join(directory, '../public', file)));
}
app.use((_req, res) => res.status(503).json({ error: "Admin service not yet available" }));
app.listen(port, host, () => console.log("Admin server listening on " + host + ":" + port));
