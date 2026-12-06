"""Build and execute the real stack on an isolated, disposable Docker network.

No Replit database credentials are passed to containers. A random local-only
database password lives in the child process environment and is never printed.
"""
import os
from pathlib import Path
import secrets
import subprocess
import uuid

ROOT = Path(__file__).resolve().parents[1]
env = os.environ.copy()
env.update(POSTGRES_PASSWORD=secrets.token_hex(24), FIXDESK_IMAGE_TAG="verification",
           PUBLIC_ORIGIN="http://localhost:3000")
compose = ["docker", "compose", "--project-name", "fixdesk-verify-" + uuid.uuid4().hex[:8]]


def run(*args):
    subprocess.run([*compose, *args], cwd=ROOT, env=env, check=True)


try:
    run("config", "--quiet")
    run("--progress", "plain", "build")
    run("up", "--detach", "--wait", "--wait-timeout", "120")
    for action in ("initial", "snapshot", "priority", "auth"):
        run("exec", "-T", "backend", "python", "-m", "backend.manage", action, "--development")
    run("exec", "-T", "backend", "python", "-m", "pytest", "tests", "-q")
    # Container-to-container network plus actual production Next.js HTTP process.
    run("exec", "-T", "frontend", "node", "-e",
        "Promise.all([fetch('http://localhost:3000/login'),fetch('http://backend:8080/api/health'),"
        "fetch('http://localhost:3000/api/me')]).then(async r=>{"
        "if(r[0].status!==200||r[1].status!==200||r[2].status!==401)process.exit(1);"
        "console.log('Docker HTTP: Next.js login 200, FastAPI health 200, proxied unauthenticated API 401')})"
        ".catch(()=>process.exit(1))")
    print("DOCKER EXECUTION VERIFIED: both images built, stack ran, real PostgreSQL migrations and tests passed.")
finally:
    # Removes only this script's uniquely named containers and disposable volume.
    subprocess.run([*compose, "down", "--volumes", "--remove-orphans"], cwd=ROOT, env=env, check=False)
