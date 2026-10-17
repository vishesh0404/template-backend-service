# Create a service from this template

```bash
gh repo create norden-technology/<product>-norden-api \
  --template norden-technology/template-backend-service \
  --private \
  --clone
cd <product>-norden-api
python scripts/rename_service.py <product>-norden-api
```

Then change:

- the database name in `.env.example`
- the image tag used by the product pipeline
- the OpenAPI title via `APP_NAME`
- any sample route the product does not want to keep

Confirm `git remote -v` points at the new repository. The generated project must not depend on `template-backend-service` at build or runtime.
