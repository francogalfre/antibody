const SECURE_PROTOCOL = "https:";
const LOCAL_PROTOCOL = "http:";
const LOCAL_HOSTNAME = "localhost";

export function isSecureUrl(candidate: string, isProduction: boolean): boolean {
  const url = URL.parse(candidate);

  if (!url) {
    return false;
  }

  if (url.protocol === SECURE_PROTOCOL) {
    return true;
  }

  return !isProduction && url.protocol === LOCAL_PROTOCOL && url.hostname === LOCAL_HOSTNAME;
}
