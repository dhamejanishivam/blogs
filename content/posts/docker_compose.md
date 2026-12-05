+++
date = '2026-12-05'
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
docker compose up -d          # create and start everything in the background
docker compose ps             # show the state of the services
docker compose logs -f web    # follow the logs of one service
docker compose restart web    # restart one service
docker compose down           # stop and remove containers and networks
```

`docker compose down` keeps images and named volumes. Adding `-v` also deletes named volumes, so treat `docker compose down -v` as destructive.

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

Three things to notice. First, the app reaches the database at the hostname `db`, which is the service name. Compose puts every service on the same network and gives it DNS. Second, `db-data` is a named volume declared at the bottom of the file, so the data survives a recreate. Third, `depends_on` only controls start order. It does not wait for PostgreSQL to accept connections, so the application still needs its own retry logic.

`build: .` builds an image from the Dockerfile in the same directory. If you do not need a custom image, use `image:` instead.

### Configuration and secrets

Values can be passed in from the environment:

```yaml
environment:
  POSTGRES_PASSWORD: ${DB_PASSWORD}
```

Compose reads a `.env` file next to the Compose file automatically. Keep that file out of version control. Do not hardcode passwords in a file you intend to publish.

The old `version:` key is no longer needed and is ignored by current versions of Compose.

### Common mistakes

- Using `expose` when you mean `ports`. `expose` only documents a port inside the network; `ports` publishes it to the host.
- Editing a Compose file and expecting running containers to change. Re-run `docker compose up -d` so Compose can recreate what changed.
- Forgetting that `down -v` removes database data.
- Assuming `depends_on` means the dependency is ready. It only means the container was started.

## References

[1] . Docker : <a href='https://docs.docker.com/compose/'>Docker Compose overview</a>

[2] . Docker : <a href='https://docs.docker.com/reference/compose-file/'>Compose file reference</a>

[3] . Docker : <a href='https://docs.docker.com/reference/cli/docker/compose/'>Compose CLI reference</a>
