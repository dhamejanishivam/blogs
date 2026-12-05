+++
date = '2025-12-09'
draft = false
title = 'Docker Compose for Beginners'
+++

Docker Compose runs a multi-container application from a single YAML file. Instead of typing long `docker run` commands every time, you describe the services once and start them together.

### A minimal Compose file

Save this as `docker-compose.yml` in a directory that also contains a folder named `html` with an `index.html` file inside it:

```yaml
services:
  web:
    image: nginx:alpine
    ports:
      - "8080:80"
    volumes:
      - ./html:/usr/share/nginx/html:ro
```

`services` is where each container is defined. `image` is the image to pull. `ports` maps a host port to a container port, written as `host:container`. `volumes` mounts a host path into the container, and the `:ro` suffix makes it read-only. Relative paths are resolved from the location of the Compose file, not from the directory where you run the command.

### The commands you will use most

```bash
docker compose config        # show the merged, validated configuration
docker compose up -d         # create and start everything in the background
docker compose ps            # show the state of the services
docker compose logs -f web   # follow the logs of one service
docker compose restart web   # restart one service
docker compose pull          # pull newer images
docker compose down          # stop and remove containers and networks
```

`config` is useful before starting anything, because it shows exactly what Compose understood from your file. `down` keeps images and named volumes. Adding `-v` also deletes named volumes, so treat `docker compose down -v` as destructive.

### Adding a database

```yaml
services:
  db:
    image: postgres:16
    environment:
      POSTGRES_PASSWORD: example
    volumes:
      - db-data:/var/lib/postgresql/data
    restart: unless-stopped

  app:
    build: .
    depends_on:
      - db
    environment:
      DATABASE_URL: postgres://postgres:example@db:5432/app
    restart: unless-stopped

volumes:
  db-data:
```

Three things to notice. First, the app reaches the database at the hostname `db`, which is the service name. Compose puts every service on the same network and gives it DNS. Second, `db-data` is a named volume declared at the bottom of the file, so the data survives a recreate. Third, `depends_on` in this short form only controls start order. It does not wait for PostgreSQL to accept connections, so the application still needs its own retry logic.

`build: .` builds an image from the Dockerfile in the same directory. If you do not need a custom image, use `image:` instead.

### Bind mounts and named volumes

Both keep data outside the container, but they solve different problems:

```yaml
services:
  app:
    image: myapp:latest
    volumes:
      - ./config/app.conf:/etc/app.conf:ro
      - app-data:/var/lib/app

volumes:
  app-data:
```

The first entry is a bind mount. It points at a real path on the host, which is handy for configuration files you edit yourself. The second is a named volume. Docker creates and manages it, and it is the better choice for data a database or application writes. A named volume survives `docker compose down` but not `down -v`.

### Health checks

A command in `depends_on` only says that a container started. A health check says that it is ready:

```yaml
services:
  db:
    image: postgres:16
    environment:
      POSTGRES_PASSWORD: ${DB_PASSWORD}
    volumes:
      - db-data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres"]
      interval: 10s
      timeout: 5s
      retries: 5

  app:
    build: .
    depends_on:
      db:
        condition: service_healthy
```

The long form of `depends_on` with `condition: service_healthy` makes Compose wait until the database passes its check before starting the app. The check itself runs inside the container, so it must use a command that exists there.

### Networking between services

Every service joins a default network and can reach any other service by its name. That is why the database is `db` and not `localhost`. Only ports listed under `ports` are available to the host. The `expose` key only documents a port for other services; it does not publish it to the host.

If you want services in their own network, declare one and attach them:

```yaml
services:
  app:
    networks: [backend]
  db:
    networks: [backend]

networks:
  backend:
```

### Updating a running stack

After editing a Compose file, run `docker compose up -d` again. Compose compares the new configuration with the running containers and recreates only the services that changed. Pair it with `docker compose pull` when you want newer images. Check the result with `docker compose ps` and `docker compose logs -f` rather than assuming the restart worked.

### Configuration and secrets

Values can be passed in from the environment:

```yaml
environment:
  POSTGRES_PASSWORD: ${DB_PASSWORD}
```

Compose reads a `.env` file next to the Compose file automatically. Keep that file out of version control. Do not hardcode passwords in a file you intend to publish.

The old `version:` key is no longer needed and is ignored by current versions of Compose.

### Common mistakes

- Using `expose` when you mean `ports`.
- Editing a Compose file without running `up -d` again.
- Assuming `depends_on` means the dependency is ready; use a health check for that.
- Forgetting that `down -v` removes database data.
- Running Compose from another directory and wondering why relative paths changed.

## References

[1] . Docker : <a href='https://docs.docker.com/compose/'>Docker Compose overview</a>

[2] . Docker : <a href='https://docs.docker.com/reference/compose-file/'>Compose file reference</a>

[3] . Docker : <a href='https://docs.docker.com/reference/cli/docker/compose/'>Compose CLI reference</a>
