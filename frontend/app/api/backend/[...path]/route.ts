import { NextRequest, NextResponse } from "next/server";

type RouteContext = {
  params: Promise<{ path: string[] }>;
};

const UUID =
  "[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}";

const policies: Record<string, RegExp[]> = {
  GET: [
    /^\/health$/,
    /^\/api\/v1\/enquiries$/,
    /^\/api\/v1\/leads$/,
    /^\/api\/v1\/documents$/,
    /^\/api\/v1\/evaluations$/,
    /^\/api\/v1\/evaluations\/latest$/,
    new RegExp(`^/api/v1/enquiries/${UUID}$`),
    new RegExp(`^/api/v1/leads/${UUID}$`),
    new RegExp(`^/api/v1/evaluations/${UUID}$`),
  ],
  POST: [
    /^\/api\/v1\/agents\/chat$/,
    /^\/api\/v1\/enquiries$/,
    /^\/api\/v1\/leads$/,
  ],
  PATCH: [
    new RegExp(`^/api/v1/leads/${UUID}$`),
  ],
};

function errorResponse(
  status: number,
  code: string,
  message: string,
) {
  return NextResponse.json(
    {
      success: false,
      message,
      data: null,
      error: { code, message, field: null },
    },
    {
      status,
      headers: { "Cache-Control": "no-store" },
    },
  );
}

async function proxy(
  request: NextRequest,
  context: RouteContext,
) {
  const { path } = await context.params;
  const endpoint = "/" + path.join("/");

  const allowed = policies[request.method]?.some(
    (pattern) => pattern.test(endpoint),
  );

  if (!allowed) {
    return errorResponse(
      404,
      "NOT_FOUND",
      "Endpoint not available.",
    );
  }

  // Basic cross-origin protection for browser writes.
  if (request.method !== "GET") {
    const origin = request.headers.get("origin");

    const allowedOrigins = (
      process.env.FRONTEND_ALLOWED_ORIGINS ?? ""
    )
      .split(",")
      .map((value) => value.trim())
      .filter(Boolean);

    if (!origin || !allowedOrigins.includes(origin)) {
      return errorResponse(
        403,
        "FORBIDDEN",
        "Request origin not allowed.",
      );
    }
  }

  const baseUrl = process.env.BACKEND_API_URL;
  const apiKey = process.env.INTERNAL_API_KEY;

  if (!baseUrl || !apiKey) {
    return errorResponse(
      503,
      "SERVICE_UNAVAILABLE",
      "Backend service unavailable.",
    );
  }

  try {
    const target = new URL(endpoint, baseUrl);
    target.search = request.nextUrl.search;

    const headers = new Headers({
      Accept: "application/json",
      "X-API-Key": apiKey,
    });

    let body: string | undefined;

    if (request.method !== "GET") {
      body = await request.text();

      if (new TextEncoder().encode(body).length > 32768) {
        return errorResponse(
          413,
          "PAYLOAD_TOO_LARGE",
          "Request payload is too large.",
        );
      }

      headers.set("Content-Type", "application/json");
    }

    const upstream = await fetch(target, {
      method: request.method,
      headers,
      body,
      cache: "no-store",
      redirect: "error",
      signal: AbortSignal.timeout(235000),
    });

    const responseHeaders = new Headers({
      "Content-Type": "application/json",
      "Cache-Control": "no-store",
    });

    const retryAfter = upstream.headers.get("Retry-After");

    if (retryAfter) {
      responseHeaders.set("Retry-After", retryAfter);
    }

    const payload = await upstream.json();

    return NextResponse.json(payload, {
      status: upstream.status,
      headers: responseHeaders,
    });

  } catch {
    return errorResponse(
      502,
      "BACKEND_UNAVAILABLE",
      "Unable to connect to backend service.",
    );
  }
}

export const GET = proxy;
export const POST = proxy;
export const PATCH = proxy;
