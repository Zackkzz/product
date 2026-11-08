export class ApiError extends Error {
  constructor(message: string, readonly status: number, readonly code?: string) {
    super(message);
  }
}

export async function responseError(response: Response): Promise<ApiError> {
  const body: unknown = await response.json().catch(() => null);
  const error = body && typeof body === "object" && "error" in body && typeof body.error === "string"
    ? body.error : "The service could not complete the request (" + response.status + ").";
  const code = body && typeof body === "object" && "code" in body && typeof body.code === "string"
    ? body.code : undefined;
  return new ApiError(error, response.status, code);
}

export async function apiRequest<T>(path: string, body?: object, signal?: AbortSignal): Promise<T> {
  const timeout = AbortSignal.timeout(path === "/api/debrief" ? 110_000 : 35_000);
  try {
    const response = await fetch(path, {
      cache: "no-store",
      signal: signal ? AbortSignal.any([signal, timeout]) : timeout,
      ...(body ? {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
      } : {}),
    });
    if (!response.ok) throw await responseError(response);
    return await response.json() as T;
  } catch (error) {
    if (timeout.aborted && !signal?.aborted) {
      throw new ApiError("The service took too long to respond. Please try again.", 408, "request_timeout");
    }
    throw error;
  }
}
