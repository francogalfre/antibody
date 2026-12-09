const STATUS_UNAUTHORIZED = 401;
const STATUS_FORBIDDEN = 403;
const STATUS_BAD_REQUEST = 400;
const STATUS_CONFLICT = 409;

export function respondUnauthorized(message: string): Response {
  return Response.json({ error: message }, { status: STATUS_UNAUTHORIZED });
}

export function respondForbidden(message: string): Response {
  return Response.json({ error: message }, { status: STATUS_FORBIDDEN });
}

export function respondBadRequest(message: string): Response {
  return Response.json({ error: message }, { status: STATUS_BAD_REQUEST });
}

export function respondInactive(): Response {
  return Response.json(
    { error: "Antibody is inactive for this repository. Activate it in the dashboard." },
    { status: STATUS_CONFLICT },
  );
}
