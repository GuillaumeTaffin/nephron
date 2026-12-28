import { defineConfig } from "vite-plus";

export default defineConfig({
  // One file is enough for a page that is opened in the morning and closed at night.
  build: { rolldownOptions: { output: { codeSplitting: false } } },
});
