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
