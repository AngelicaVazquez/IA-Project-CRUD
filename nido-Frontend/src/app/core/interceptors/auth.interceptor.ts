import { HttpInterceptorFn } from '@angular/common/http';

const TOKEN_KEY = 'nido_token';

export const authInterceptor: HttpInterceptorFn = (req, next) => {
  const token = sessionStorage.getItem(TOKEN_KEY);
  if (!token || req.url.startsWith('/api/auth/')) {
    return next(req);
  }

  return next(
    req.clone({
      setHeaders: { Authorization: `Bearer ${token}` },
    }),
  );
};
