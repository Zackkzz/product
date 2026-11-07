export async function responseError(response: Response): Promise<Error> {
  const body = await response.json().catch(() => null) as { error?: string } | null;
  return new Error(body?.error || `The service could not complete the request (${response.status}).`);
}

export async function apiRequest<T>(path: string, body?: object): Promise<T> {
  const response = await fetch(path, body ? {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  } : undefined);
  if (!response.ok) throw await responseError(response);
  return response.json() as Promise<T>;
}
