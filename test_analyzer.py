from dotenv import load_dotenv
from analyzer import analyze_job

load_dotenv(override=True)

SAMPLE_JD = """
Senior Backend Engineer — Fintech (Remote, US)
We're looking for a Senior Backend Engineer to design and scale our payments platform.
Required:
- 5+ years Python (FastAPI or Django)
- Strong PostgreSQL and Redis
- Experience with AWS (ECS, Lambda, RDS)
- Docker + Kubernetes in production
- Solid understanding of REST and event-driven architecture
Nice to have:
- Go or Rust
- Kafka / RabbitMQ
- Terraform / IaC
"""

if __name__ == "__main__":
    print("Calling Groq API using model:", __import__('analyzer').MODEL)
    result = analyze_job(SAMPLE_JD)
    print("\n✅ SUCCESS! Here is the JSON:\n")
    print(result.model_dump_json(indent=2))
