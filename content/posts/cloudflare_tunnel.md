+++
date = '2026-12-05'
draft = false
title = 'Cloudflare Tunnel Without a Public IP'
+++

Some home connections do not give you a public IPv4 address. The router has a private address on the ISP side, so port forwarding can never reach your server. Cloudflare Tunnel solves this by having the server connect out to Cloudflare. Traffic then comes back through that connection, and no inbound port has to be opened.

### What you need

- A domain added to Cloudflare.
- A server that can make outbound HTTPS connections.
- The service you want to publish listening locally, for example on `localhost:8080`.

### How a request reaches your server

1. `cloudflared` runs on your server and opens outbound connections to Cloudflare's edge.
2. In the Zero Trust dashboard you create a tunnel and add a public hostname, for example `app.example.com`, pointing to `http://localhost:8080`.
3. Cloudflare creates the DNS record for that hostname.
4. A visitor opens the hostname. Cloudflare sends the request down the existing tunnel to `cloudflared`.
5. `cloudflared` forwards it to `localhost:8080` on your server.

The connection is always initiated from your side. There is no need for a public IP, port forwarding, or a VPN for visitors.

### Running cloudflared with Docker

```bash
docker run -d --name cloudflared --restart unless-stopped \
  cloudflare/cloudflared:latest \
  tunnel --no-autoupdate run --token <TOKEN>
```

Create the tunnel in Zero Trust, under Networks -> Tunnels, and copy the token from the tunnel page. The token is a secret: anyone who has it can connect to your tunnel. Do not put it in a public repository or paste it into a screenshot.

With a Compose file, pass it as an environment variable or mount a config file instead of writing it directly into the file.

### Adding a public hostname

On the tunnel page, open the Public Hostname tab and add a new one:

- Subdomain: `app`
- Domain: `example.com`
- Service type: `HTTP`
- URL: `localhost:8080`

Save it. Cloudflare adds the DNS record and the hostname starts working once the tunnel shows as healthy.

### Keeping the origin private

Bind the service to `127.0.0.1` where possible. If it has to listen on all interfaces, limit access at the firewall so only the tunnel path is reachable from outside.

Use Cloudflare Access if only certain people should open an admin page. It checks identity before the request ever reaches your server.

If a path is public, make sure it is really safe to expose. A dashboard with no login becomes an open dashboard the moment it has a hostname.

### Checking that it works

```bash
docker logs cloudflared
curl -I https://app.example.com
```

Healthy tunnels log registered connections. If the hostname returns a Cloudflare error page, check the tunnel status first, then the service URL in the Public Hostname settings, and finally that the local service is actually listening on the port you entered.

One detail that catches people out: `localhost` in the service URL means localhost **on the machine running cloudflared**. If `cloudflared` runs in a container, `localhost` points at that container, not the host. Use the host's LAN address or run the container with host networking in that case.

## References

[1] . Cloudflare : <a href='https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/'>Cloudflare Tunnel documentation</a>

[2] . Cloudflare : <a href='https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/deploy-tunnels/deployment-guides/docker/'>Run a tunnel with Docker</a>

[3] . Cloudflare : <a href='https://developers.cloudflare.com/cloudflare-one/applications/configure-apps/self-hosted-apps/'>Cloudflare Access</a>
