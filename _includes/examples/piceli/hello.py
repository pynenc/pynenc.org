from piceli import App

app = App("hello")
web = app.deployment(
    "web",
    image="docker.io/library/nginx:1.27",
    ports=[80],
    ready=app.probe.http("/", 80),
)
app.service(web, port=80)
