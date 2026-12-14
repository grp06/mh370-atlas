import { defineConfig } from 'vite'

// Vite serves literal files in public/ during development but skips directory indexes.
function serveNotebook(server) {
  server.middlewares.use((req, res, next) => {
    if (/^\/notebook\/?(?:\?|$)/.test(req.url)) req.url = '/notebook/index.html'
    next()
  })
}
export default defineConfig({
  plugins: [
    { name: 'field-notebook', configureServer: serveNotebook, configurePreviewServer: serveNotebook },
  ],
  build: {
    rolldownOptions: {
      input: [
        'index.html',
        ...['sumatra', 'sonar', 'voyages', 'chagos', 'seventh-arc', 'diego-garcia', 'open'].map(
          (p) => p + '/index.html'
        ),
      ],
      output: {
        codeSplitting: {
          groups: [
            { name: 'three-core', test: /three\/build\/three\.core/ },
            { name: 'three-renderer', test: /three\/build\/three\.module/ },
          ],
        },
      },
    },
  },
})
