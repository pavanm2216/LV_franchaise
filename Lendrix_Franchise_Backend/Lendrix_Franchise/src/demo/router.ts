// Runs existing demo workflows locally, without HTTP or server dependencies.
export interface DemoRequest {
  headers: { authorization?: string };
  body: Record<string, any>;
  params: Record<string, string>;
  query: Record<string, string>;
}

export interface DemoResponse {
  status(code: number): DemoResponse;
  json(data: unknown): void;
}

export type NextFunction = () => void;
type Handler = (req: DemoRequest, res: DemoResponse, next: NextFunction) => void;

export class DemoRouter {
  private routes: { method: string; path: string; handlers: Handler[] }[] = [];

  get(path: string, ...handlers: Handler[]) { this.routes.push({ method: 'GET', path, handlers }); }
  post(path: string, ...handlers: Handler[]) { this.routes.push({ method: 'POST', path, handlers }); }
  patch(path: string, ...handlers: Handler[]) { this.routes.push({ method: 'PATCH', path, handlers }); }

  async request(url: string, options: RequestInit = {}): Promise<Response> {
    const target = new URL(url, 'https://demo.local');
    const segments = target.pathname.split('/');
    const route = this.routes.find((candidate) => {
      const parts = candidate.path.split('/');
      return candidate.method === (options.method ?? 'GET').toUpperCase()
        && parts.length === segments.length
        && parts.every((part, i) => part.startsWith(':') || part === segments[i]);
    });
    if (!route) return Response.json({ error: 'Unknown demo action.' }, { status: 404 });
    const params: Record<string, string> = {};
    route.path.split('/').forEach((part, i) => {
      if (part.startsWith(':')) params[part.slice(1)] = decodeURIComponent(segments[i]);
    });
    const req: DemoRequest = {
      headers: { authorization: new Headers(options.headers).get('Authorization') ?? undefined },
      body: options.body ? JSON.parse(String(options.body)) : {},
      params,
      query: Object.fromEntries(target.searchParams),
    };
    let status = 200;
    let response: Response | undefined;
    const res: DemoResponse = {
      status(code) { status = code; return res; },
      json(data) { response = Response.json(data, { status }); },
    };
    let index = 0;
    const next = () => { route.handlers[index++]?.(req, res, next); };
    next();
    if (!response) throw new Error('Demo action did not return a result.');
    return response;
  }
}
