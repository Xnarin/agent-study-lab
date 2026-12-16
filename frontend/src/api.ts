export type Row = Record<string, any>;
export async function api(
  path: string,
  data?: Row,
  method = data ? "POST" : "GET",
): Promise<Row> {
  const response = await fetch("/api/" + path, {
    method,
    headers: {
      "X-ASL-Token":
        document.querySelector<HTMLMetaElement>('meta[name="asl-token"]')
          ?.content ?? "",
      ...(data instanceof FormData
        ? {}
        : { "Content-Type": "application/json" }),
    },
    body:
      data instanceof FormData
        ? data
        : data
          ? JSON.stringify(
              method === "POST"
                ? { request_id: crypto.randomUUID(), ...data }
                : data,
            )
          : undefined,
  });
  const value = await response.json();
  if (!response.ok) throw new Error(value.message + " (" + value.code + ")");
  return value;
}
export async function all(path: string) {
  const rows: Row[] = [];
  let cursor: number | null = 0;
  do {
    const result = await api(
      path + (path.includes("?") ? "&" : "?") + "limit=100&cursor=" + cursor,
    );
    rows.push(...result.items);
    cursor = result.cursor;
  } while (cursor !== null);
  return rows;
}
export const go = (path: string) => {
  location.hash = path;
};
