import { PropsWithChildren } from "react";
import { FluentProvider } from "@fluentui/react-components";
import { ThemeContext } from "./ThemeContext";
import { useThemeProvider } from "./useThemeProvider";

export function ThemeProvider({ children }: PropsWithChildren): JSX.Element {
  const themeContext = useThemeProvider();

  return (
    <ThemeContext.Provider value={themeContext}>
      <FluentProvider theme={{ ...themeContext.themeStyles, colorBrandBackground: "#0074b8", colorBrandBackgroundHover: "#005e96", colorBrandForeground1: "#006da8" }}>
        {children}
      </FluentProvider>
    </ThemeContext.Provider>
  );
}
