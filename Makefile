.PHONY: install test lint run up down cluster deploy argocd

install:
	pip install -r requirements-dev.txt

test:
	pytest -q

lint:
	flake8 app tests --max-line-length=100

run:
	python app/main.py

up:
	docker compose up --build -d

down:
	docker compose down

cluster:
	kind create cluster --name devops

deploy:
	docker build -t devops-app:local .
	kind load docker-image devops-app:local --name devops
	helm upgrade --install devops-app helm/devops-app \
	  --set image.repository=devops-app --set image.tag=local \
	  -n devops-app --create-namespace

argocd:
	kubectl create namespace argocd --dry-run=client -o yaml | kubectl apply -f -
	kubectl apply -n argocd -f https://raw.githubusercontent.com/argoproj/argo-cd/stable/manifests/install.yaml
