function apply(a, op, b) {
  switch (op) {
    case '+': return a + b;
    case '−': return a - b;   // careful: display char U+2212 minus sign!
    case '×': return a * b;
    case '÷': return a / b;
  }
  return b;
}
