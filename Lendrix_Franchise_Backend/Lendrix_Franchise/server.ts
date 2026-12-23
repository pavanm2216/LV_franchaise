// Compatibility entry point: serve the UI without an API backend.
import { createServer } from 'vite';
const server = await createServer({ server: { port: 3000, host: '0.0.0.0' } });
await server.listen();
server.printUrls();
