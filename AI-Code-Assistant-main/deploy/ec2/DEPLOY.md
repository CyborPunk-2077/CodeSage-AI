# AWS EC2 Deployment

This project is prepared for containerized deployment on an Amazon EC2 Linux instance.

## Recommended instance

- AMI: Amazon Linux 2023
- Instance type: `t3.small` or larger for steady model-backed use
- Storage: 16 GB gp3

## Security group

- Allow `HTTP` on port `80`
- Allow `SSH` on port `22` only from your IP if using SSH

## Steps on the instance

1. Connect to the instance.
2. Copy the project or clone the repository.
3. Create a `.env` file in the project root.
4. Run:

```bash
chmod +x deploy/ec2/bootstrap.sh
./deploy/ec2/bootstrap.sh <your_git_repo_url>
```

If you copied the project manually instead of cloning, run:

```bash
sudo dnf update -y
sudo dnf install -y docker
sudo systemctl enable docker
sudo systemctl start docker
docker compose -f docker-compose.ec2.yml up -d --build
```

## Environment variables

Set these in `.env` before starting:

```env
OPENAI_API_KEY=your_provider_key
OPENAI_MODEL=models/gemini-2.5-flash
MAX_CONTEXT_FILES=8
MAX_CONTEXT_CHARS=16000
```

## Verification

After startup:

```bash
curl http://127.0.0.1/api/health
curl http://127.0.0.1/
```

If port 80 is open in the security group, the app will be reachable at:

```text
http://<your-ec2-public-ip>/
```
