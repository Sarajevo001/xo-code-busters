import express from 'express';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const directory = path.dirname(fileURLToPath(import.meta.url));

const app = express();
const port = Number(process.env.PORT || 3000);

app.use(express.json());

app.get("/api/health", (req, res) => {
    res.json({ status: "ok" });
});

app.post("/api/hello", (req, res) => {
    res.json({ message: `Hello, ${req.body.name}` });
});

app.get('/client/mock.html', (_req, res) => res.sendFile(path.join(directory, '../public/client/mock.html')));

app.use("/apps", express.static(
    path.join(directory, "../public/apps")
));

app.use(express.static(
    path.join(directory, "../public")
));

app.use((req, res) => {
    res.status(404).json({ error: "Not Found" });
});

app.listen(port, "127.0.0.1", () => {
    console.log(`Server started: http://127.0.0.1:${port}`);
});
