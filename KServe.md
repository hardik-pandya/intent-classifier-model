## 1. Install Cert Manager

1. For Model Serving endpoint we need to use SSL

`kubectl apply -f https://github.com/cert-manager/cert-manager/releases/latest/download/cert-manager.yaml`

make sure pods are up

`kubectl get pods -n cert-manager`

## 2. Next, we need to install Custom Resource Definition (pre-requisites before installing K8s controller for e.g kserve, istio, KRDs) 

 CRDs establish the required structure within your Kubernetes cluster so the primary KServe controller can successfully manage ML model lifecycles (such as deploying, scaling, and routing traffic to them

`kubectl create namespace kserve`
`helm install kserve-crd oci://ghcr.io/kserve/charts/kserve-crd \
--version v0.16.0 \
-n kserve
--wait`

or download helm chart first and unzip it
helm pull oci://ghcr.io/kserve/charts/kserve-crd --version v0.16.0
tar -zxvf kserve-crd-v0.16.0.tgz

and then install to kserve namespace
helm install kserve-crd ./kserve-crd -n kserve

https://github.com/hardik-pandya/intent-classifier-model/releases/download/v1.0/intent_model.pkl
eksctl create cluster \
  --name kserve-demo-cluster \
  --region us-east-1 \
  --version 1.32 \
  --nodegroup-name standard-workers \
  --node-type t3.medium \
  --nodes 2 \
  --nodes-min 1 \
  --nodes-max 3 \
  --managed

## 3. Install KServer Controller
helm install kserve oci://ghcr.io/kserve/charts/kserve \
  --version v0.16.0 \
  -n kserve \
  --set kserve.controller.deploymentMode=RawDeployment \
  --set kserve.defaultClusterServingRuntime.enabled=false


  aws eks update-kubeconfig --region us-east-1 --name kserve-demo-cluster


curl -X POST \
   http://localhost:8080/v1/models/intent-classifier:predict \
   -H "Content-Type: application/json" \
   -d '{"text": "how to reset password?"}'

kubectl create namespace intent

cat <<EOF | kubectl apply -n intent -f -
apiVersion: serving.kserve.io/v1beta1
kind: InferenceService
metadata:
  name: intent-classifier
spec:
  predictor:
    model:
      modelFormat:
        name: sklearn
      storageUri: "model-URL"
      resources:
        requests:
          cpu: "100m"
          memory: "512Mi"
        limits:
          cpu: "1"
          memory: "1Gi"
EOF

kubectl get inferenceservice intent-classifier -n intent

## Kserve Model Serving via Inference Service
curl -X POST \
   http://localhost:8080/v1/models/intent-classifier:predict \
   -H "Content-Type: application/json" \
   -d '{"text": "how to reset password?"}'

## InferenceService End-End Flow
graph TD
    %% Styling
    classDef endpoint fill:#1f77b4,stroke:#11558c,stroke-width:2px,color:#fff;
    classDef inference fill:#2ca02c,stroke:#1a661a,stroke-width:2px,color:#fff;
    classDef external fill:#7f7f7f,stroke:#4d4d4d,stroke-width:2px,color:#fff;

    %% External Client Space
    Client[External Client / Web App]:::external

    subgraph InferenceService_Endpoint [What the InferenceService Endpoint Does for You]
        URL[1. Unified V2 URL Route<br>http://.../v2/models/intent-classifier/infer]:::endpoint
        Mesh[2. Service Mesh & Traffic Routing<br>Istio / Envoy Proxy]:::endpoint
        Server[3. Network Protocol Server<br>Uvicorn REST Port 8080 / gRPC Port 8081]:::endpoint
        Queue[4. Intelligent Queue Sidecar<br>Queue-Proxy Concurrency Control]:::endpoint
    end

    subgraph Model_Predictor [Where Inference Fits In]
        Runtime[5. Serving Runtime<br>kserve-container / MLServer]:::inference
        Math[6. Mathematical Inference Loop<br>scikit-learn Pipeline .predict]:::inference
    end

    %% Data Flow Connections
    Client -->|Sends REST/gRPC Payload| URL
    URL --> Mesh
    Mesh --> Server
    Server --> Queue
    
    %% Passing data to the inference layer
    Queue -->|Unpackages HTTP & Hands Over Tensors| Runtime
    Runtime -->|Executes Pipeline Math| Math
    
    %% Return Path
    Math -->|Generates Output Array| Runtime
    Runtime -->|Formats V2 JSON Response| Server
    Server -->|Returns HTTP 200 OK| Client

##  KServer InferenceService in Action

```
~ $ kubectl logs -f intent-classifier-predictor-6c9764df66-nvcpc -c kserve-container -n intent
/prod_venv/lib/python3.11/site-packages/sklearn/base.py:376: InconsistentVersionWarning: Trying to unpickle estimator CountVectorizer from version 1.8.0 when using version 1.5.2. This might lead to breaking code or invalid results. Use at your own risk. For more info please refer to:
https://scikit-learn.org/stable/model_persistence.html#security-maintainability-limitations
  warnings.warn(
/prod_venv/lib/python3.11/site-packages/sklearn/base.py:376: InconsistentVersionWarning: Trying to unpickle estimator MultinomialNB from version 1.8.0 when using version 1.5.2. This might lead to breaking code or invalid results. Use at your own risk. For more info please refer to:
https://scikit-learn.org/stable/model_persistence.html#security-maintainability-limitations
  warnings.warn(
/prod_venv/lib/python3.11/site-packages/sklearn/base.py:376: InconsistentVersionWarning: Trying to unpickle estimator Pipeline from version 1.8.0 when using version 1.5.2. This might lead to breaking code or invalid results. Use at your own risk. For more info please refer to:
https://scikit-learn.org/stable/model_persistence.html#security-maintainability-limitations
  warnings.warn(
2026-06-29 10:55:37.178 1 kserve INFO [model_server.py:register_model():406] Registering model: intent-classifier
2026-06-29 10:55:37.179 1 kserve INFO [model_server.py:setup_event_loop():286] Setting max asyncio worker threads as 6
2026-06-29 10:55:37.208 1 kserve INFO [server.py:_register_endpoints():111] OpenAI endpoints not registered
2026-06-29 10:55:37.208 1 kserve INFO [server.py:_register_endpoints():119] Time series endpoints not registered
2026-06-29 10:55:37.208 1 kserve INFO [server.py:start():170] Starting uvicorn with 1 workers
2026-06-29 10:55:37.302 1 uvicorn.error INFO:     Started server process [1]
2026-06-29 10:55:37.302 1 uvicorn.error INFO:     Waiting for application startup.
2026-06-29 10:55:37.304 1 kserve INFO [server.py:start():70] Starting gRPC server with 4 workers
2026-06-29 10:55:37.304 1 kserve INFO [server.py:start():71] Starting gRPC server on [::]:8081
2026-06-29 10:55:37.305 1 uvicorn.error INFO:     Application startup complete.
2026-06-29 10:55:37.305 1 uvicorn.error INFO:     Uvicorn running on http://0.0.0.0:8080 (Press CTRL+C to quit)
2026-06-29 11:04:58.792 1 kserve ERROR [errors.py:inference_error_handler():136] Exception:
```
