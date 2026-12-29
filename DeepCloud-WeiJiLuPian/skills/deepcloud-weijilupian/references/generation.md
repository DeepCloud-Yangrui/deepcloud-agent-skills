# Generation and recovery

Create one request only after the state preflight succeeds:

```powershell
python scripts/transport_guard.py PROJECT_DIR S01 prompt.txt
```

The request records project, shot, segment, hard dependencies, exact prompt, 9:16 output profile, and a collision-safe expected filename. Pass the prompt to the chosen image generator without adding plot facts. A subscription worker may use `build_worker_prompt()` from `subscription_image_bridge.py`.

Ingest a returned image with its request JSON:

```powershell
python scripts/subscription_image_bridge.py PROJECT_DIR request.json generated.png
```

Recovery accepts only an unclaimed request from the same v7 project and copies the result to a project-id/shot-id/request-id filename. It does not silently mark the image accepted; run technical checks and `record-candidate` next.
