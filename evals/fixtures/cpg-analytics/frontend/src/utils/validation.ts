// UPC-A: 12 digits, the last one a check digit.
export function isValidUpc(code: string): boolean {
  if (!/^\d{12}$/.test(code)) {
    return false;
  }
  const digits = code.split("").map(Number);
  const check = digits.pop()!;
  let total = 0;
  digits.reverse().forEach((digit, position) => {
    total += digit * (position % 2 === 0 ? 3 : 1);
  });
  return (10 - (total % 10)) % 10 === check;
}
