# Frontend - AI GPU Soundcheck

React + TypeScript frontend for the GPU audio analysis application.

## Setup

### 1. Install Dependencies

```bash
npm install
```

### 2. Configure Environment (Optional)

Create a `.env` file:

```bash
cp .env.example .env
```

For development, the Vite proxy will forward `/api/*` requests to `http://localhost:8000`.

For production, set:

```
VITE_API_URL=https://your-api-domain.com
```

### 3. Run Development Server

```bash
npm run dev
```

The app will be available at `http://localhost:5173`

## Project Structure

```
frontend/
├── src/
│   ├── pages/
│   │   ├── Home.tsx              # Landing + upload page
│   │   ├── Home.module.css
│   │   ├── Report.tsx            # Report display page
│   │   └── Report.module.css
│   ├── components/
│   │   ├── AudioUpload.tsx       # File upload component
│   │   ├── AudioUpload.module.css
│   │   ├── RiskBadge.tsx         # Risk level indicator
│   │   └── RiskBadge.module.css
│   ├── services/
│   │   └── api.ts                # API client functions
│   ├── types/
│   │   └── index.ts              # TypeScript definitions
│   ├── App.tsx                   # Main app with routing
│   ├── App.css
│   └── main.tsx                  # Vite entry point
├── index.html
├── package.json
├── tsconfig.json
└── vite.config.ts
```

## Available Scripts

### `npm run dev`
Runs the development server with hot reload.

### `npm run build`
Builds the app for production to `dist/` folder:
1. Runs TypeScript compiler to check types
2. Bundles with Vite

### `npm run preview`
Preview the production build locally.

### `npm run lint`
Runs ESLint to check for code issues.

## Development

### Adding a New Page

1. Create component in `src/pages/YourPage.tsx`
2. Create styles in `src/pages/YourPage.module.css`
3. Add route in `src/App.tsx`:

```tsx
import { YourPage } from './pages/YourPage';

// In Routes:
<Route path="/your-path" element={<YourPage />} />
```

### Adding a New Component

1. Create component in `src/components/YourComponent.tsx`
2. Create styles in `src/components/YourComponent.module.css`
3. Export and use:

```tsx
export function YourComponent({ prop }: Props) {
  return <div className={styles.container}>...</div>
}
```

### API Integration

Use the functions in `src/services/api.ts`:

```tsx
import { analyzeAudio, getReport } from '../services/api';

// Upload and analyze
const result = await analyzeAudio(file, userNotes);

// Fetch existing report
const report = await getReport(reportId);
```

## Styling

This project uses **CSS Modules** for component styling:

- Scoped to component
- No class name collisions
- Import as `import styles from './Component.module.css'`
- Use as `<div className={styles.yourClass}>`

## Type Safety

All API responses and data structures are typed in `src/types/index.ts`:

```tsx
import { ReportResponse, RiskLevel, AudioFeatures } from '../types';
```

## Production Build

```bash
# Build
npm run build

# Output will be in dist/
# Serve with any static file server (Nginx, Caddy, etc.)
```

### Nginx Configuration

```nginx
server {
    listen 80;
    server_name yourdomain.com;

    root /path/to/frontend/dist;
    index index.html;

    location / {
        try_files $uri $uri/ /index.html;
    }

    location /api {
        proxy_pass http://localhost:8000;
        proxy_set_header Host $host;
    }
}
```

## Browser Support

- Chrome/Edge (latest)
- Firefox (latest)
- Safari (latest)

## Future Features (TODO)

- [ ] Browser-based audio recording (MediaRecorder API)
- [ ] Waveform visualization
- [ ] Comparison view (multiple reports)
- [ ] Dark mode
- [ ] Accessibility improvements

## Troubleshooting

### Port Already in Use

Change the port in `vite.config.ts`:

```ts
server: {
  port: 3000,  // or any available port
}
```

### API Connection Issues

Make sure backend is running on port 8000, or update the proxy in `vite.config.ts`:

```ts
proxy: {
  '/api': {
    target: 'http://localhost:YOUR_PORT',
    changeOrigin: true,
  }
}
```

### Build Errors

Clear node_modules and reinstall:

```bash
rm -rf node_modules package-lock.json
npm install
```
