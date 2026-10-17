// Hex values for the plain-English color names services/pipeline/recommendations/
// color_palette.py's _PALETTE_COLORS actually returns -- several (e.g. "warm ivory",
// "deep teal", "soft blue") aren't valid CSS color keywords, so a plain-text
// background would silently fail. Keep in sync with that file's _PALETTE_COLORS.
export const COLOR_NAME_HEX: Record<string, string> = {
  // Spring
  coral: "#FF7F66",
  peach: "#FFCBA4",
  "warm ivory": "#F3EAD3",
  "golden yellow": "#F4C430",
  turquoise: "#40E0D0",
  // Summer
  "soft blue": "#A7C4D4",
  lavender: "#B497BD",
  "rose pink": "#E8A5B0",
  "powder blue": "#B0C4DE",
  "soft gray": "#B5B3AC",
  // Autumn
  olive: "#708238",
  rust: "#B7410E",
  mustard: "#D4A017",
  terracotta: "#C6673D",
  "deep teal": "#0F4C4C",
  // Winter
  "true red": "#C8102E",
  emerald: "#50C878",
  "royal blue": "#4169E1",
  black: "#1C1B19",
  "pure white": "#FFFFFF",
};
