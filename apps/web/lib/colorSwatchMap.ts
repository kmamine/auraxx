// Representative hex values for hair/eye color category labels -- these
// are display approximations for the visualization, not the actual
// extraction (the real pipeline works in CIELAB, not hex). See
// services/pipeline/measurements/hair_color.py and eye_color.py for the
// real category thresholds these labels come from.
export const HAIR_COLOR_HEX: Record<string, string> = {
  "gray/white": "#C9C5BE",
  "red/auburn": "#8A3B24",
  black: "#1A1512",
  "dark brown": "#3B2A1E",
  brown: "#5A3C28",
  "light brown": "#8A6239",
  blonde: "#C9A467",
};

export const EYE_COLOR_HEX: Record<string, string> = {
  blue: "#5C7A8A",
  gray: "#9A9A94",
  green: "#6E8A5E",
  hazel: "#8A7140",
  brown: "#4A3324",
};
