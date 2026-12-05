export function isValidSymbol(symbol: string): boolean {
  return /^[A-Z0-9:_-]{2,48}$/i.test(symbol.trim());
}
