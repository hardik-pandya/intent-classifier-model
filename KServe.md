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

### Working Setup

```
C~ kubectl get pods -n intent
NAME                                           READY   STATUS    RESTARTS   AGE
intent-classifier-predictor-6c9764df66-nvcpc   1/1     Running   0          42m
~ $ kubectl get svc -n intent
NAME                          TYPE        CLUSTER-IP       EXTERNAL-IP   PORT(S)   AGE
intent-classifier-predictor   ClusterIP   10.100.162.246   <none>        80/TCP    3d22h


~ $ kubectl get pods -n kserve
NAME                                         READY   STATUS    RESTARTS   AGE
kserve-controller-manager-6d49cc494f-vgjpq   2/2     Running   0          5d1h
~ $ kubectl logs kserve-controller-manager-6d49cc494f-vgjpq  -n kserve
{"level":"info","ts":"2026-06-24T09:43:26Z","logger":"setup","msg":"Setting up client for manager"}
{"level":"info","ts":"2026-06-24T09:43:26Z","logger":"setup","msg":"Setting up manager"}
{"level":"info","ts":"2026-06-24T09:43:26Z","logger":"setup","msg":"Registering Components."}
{"level":"info","ts":"2026-06-24T09:43:26Z","logger":"setup","msg":"Setting up KServe v1alpha1 scheme"}
{"level":"info","ts":"2026-06-24T09:43:26Z","logger":"setup","msg":"Setting up KServe v1beta1 scheme"}
{"level":"info","ts":"2026-06-24T09:43:26Z","logger":"setup","msg":"Setting up gateway api scheme"}
{"level":"info","ts":"2026-06-24T09:43:26Z","logger":"setup","msg":"Setting up core scheme"}
{"level":"info","ts":"2026-06-24T09:43:26Z","logger":"setup","msg":"Setting up v1beta1 controller"}
{"level":"info","ts":"2026-06-24T09:43:26Z","logger":"v1beta1Controllers.InferenceService","msg":"The InferenceService controller won't watch serving.knative.dev/v1/Service resources because the CRD is not available."}
{"level":"info","ts":"2026-06-24T09:43:26Z","logger":"v1beta1Controllers.InferenceService","msg":"The InferenceService controller won't watch keda.sh/v1/ScaledObject resources because the CRD is not available."}
{"level":"info","ts":"2026-06-24T09:43:26Z","logger":"v1beta1Controllers.InferenceService","msg":"The InferenceService controller won't watch opentelemetry-collector resources because the CRD is not available."}
{"level":"info","ts":"2026-06-24T09:43:26Z","logger":"v1beta1Controllers.InferenceService","msg":"The InferenceService controller won't watch networking.istio.io/v1beta1/VirtualService resources because the CRD is not available."}
{"level":"info","ts":"2026-06-24T09:43:26Z","logger":"setup","msg":"Setting up v1beta1 TrainedModel controller"}
{"level":"info","ts":"2026-06-24T09:43:26Z","logger":"setup","msg":"Setting up InferenceGraph controller"}
{"level":"info","ts":"2026-06-24T09:43:26Z","logger":"v1alpha1Controllers.InferenceGraph","msg":"The InferenceGraph controller won't watch serving.knative.dev/v1/Service resources because the CRD is not available."}
{"level":"info","ts":"2026-06-24T09:43:26Z","logger":"setup","msg":"setting up webhook server"}
{"level":"info","ts":"2026-06-24T09:43:26Z","logger":"setup","msg":"registering webhooks to the webhook server"}
{"level":"info","ts":"2026-06-24T09:43:26Z","logger":"controller-runtime.webhook","msg":"Registering webhook","path":"/mutate-pods"}
{"level":"info","ts":"2026-06-24T09:43:26Z","logger":"setup","msg":"registering cluster serving runtime validator webhook to the webhook server"}
{"level":"info","ts":"2026-06-24T09:43:26Z","logger":"controller-runtime.webhook","msg":"Registering webhook","path":"/validate-serving-kserve-io-v1alpha1-clusterservingruntime"}
{"level":"info","ts":"2026-06-24T09:43:26Z","logger":"setup","msg":"registering serving runtime validator webhook to the webhook server"}
{"level":"info","ts":"2026-06-24T09:43:26Z","logger":"controller-runtime.webhook","msg":"Registering webhook","path":"/validate-serving-kserve-io-v1alpha1-servingruntime"}
{"level":"info","ts":"2026-06-24T09:43:26Z","logger":"controller-runtime.builder","msg":"skip registering a mutating webhook, object does not implement admission.Defaulter or WithDefaulter wasn't called","GVK":"serving.kserve.io/v1alpha1, Kind=TrainedModel"}
{"level":"info","ts":"2026-06-24T09:43:26Z","logger":"controller-runtime.builder","msg":"Registering a validating webhook","GVK":"serving.kserve.io/v1alpha1, Kind=TrainedModel","path":"/validate-serving-kserve-io-v1alpha1-trainedmodel"}
{"level":"info","ts":"2026-06-24T09:43:26Z","logger":"controller-runtime.webhook","msg":"Registering webhook","path":"/validate-serving-kserve-io-v1alpha1-trainedmodel"}
{"level":"info","ts":"2026-06-24T09:43:26Z","logger":"controller-runtime.builder","msg":"skip registering a mutating webhook, object does not implement admission.Defaulter or WithDefaulter wasn't called","GVK":"serving.kserve.io/v1alpha1, Kind=InferenceGraph"}
{"level":"info","ts":"2026-06-24T09:43:26Z","logger":"controller-runtime.builder","msg":"Registering a validating webhook","GVK":"serving.kserve.io/v1alpha1, Kind=InferenceGraph","path":"/validate-serving-kserve-io-v1alpha1-inferencegraph"}
{"level":"info","ts":"2026-06-24T09:43:26Z","logger":"controller-runtime.webhook","msg":"Registering webhook","path":"/validate-serving-kserve-io-v1alpha1-inferencegraph"}
{"level":"info","ts":"2026-06-24T09:43:26Z","logger":"controller-runtime.builder","msg":"Registering a mutating webhook","GVK":"serving.kserve.io/v1beta1, Kind=InferenceService","path":"/mutate-serving-kserve-io-v1beta1-inferenceservice"}
{"level":"info","ts":"2026-06-24T09:43:26Z","logger":"controller-runtime.webhook","msg":"Registering webhook","path":"/mutate-serving-kserve-io-v1beta1-inferenceservice"}
{"level":"info","ts":"2026-06-24T09:43:26Z","logger":"controller-runtime.builder","msg":"Registering a validating webhook","GVK":"serving.kserve.io/v1beta1, Kind=InferenceService","path":"/validate-serving-kserve-io-v1beta1-inferenceservice"}
{"level":"info","ts":"2026-06-24T09:43:26Z","logger":"controller-runtime.webhook","msg":"Registering webhook","path":"/validate-serving-kserve-io-v1beta1-inferenceservice"}
{"level":"info","ts":"2026-06-24T09:43:26Z","logger":"controller-runtime.builder","msg":"skip registering a mutating webhook, object does not implement admission.Defaulter or WithDefaulter wasn't called","GVK":"serving.kserve.io/v1alpha1, Kind=LocalModelCache"}
{"level":"info","ts":"2026-06-24T09:43:26Z","logger":"controller-runtime.builder","msg":"Registering a validating webhook","GVK":"serving.kserve.io/v1alpha1, Kind=LocalModelCache","path":"/validate-serving-kserve-io-v1alpha1-localmodelcache"}
{"level":"info","ts":"2026-06-24T09:43:26Z","logger":"controller-runtime.webhook","msg":"Registering webhook","path":"/validate-serving-kserve-io-v1alpha1-localmodelcache"}
{"level":"info","ts":"2026-06-24T09:43:26Z","logger":"setup","msg":"Starting the Cmd."}
{"level":"info","ts":"2026-06-24T09:43:26Z","logger":"controller-runtime.metrics","msg":"Starting metrics server"}
{"level":"info","ts":"2026-06-24T09:43:26Z","logger":"controller-runtime.metrics","msg":"Serving metrics server","bindAddress":"127.0.0.1:8080","secure":false}
{"level":"info","ts":"2026-06-24T09:43:26Z","msg":"starting server","name":"health probe","addr":"[::]:8081"}
{"level":"info","ts":"2026-06-24T09:43:26Z","logger":"controller-runtime.webhook","msg":"Starting webhook server"}
{"level":"info","ts":"2026-06-24T09:43:26Z","logger":"controller-runtime.certwatcher","msg":"Updated current TLS certificate"}
{"level":"info","ts":"2026-06-24T09:43:26Z","logger":"controller-runtime.webhook","msg":"Serving webhook server","host":"","port":9443}
{"level":"info","ts":"2026-06-24T09:43:26Z","logger":"controller-runtime.certwatcher","msg":"Starting certificate poll+watcher","interval":10}
I0624 09:43:26.275280       1 leaderelection.go:257] attempting to acquire leader lease kserve/kserve-controller-manager-leader-lock...
I0624 09:43:41.801436       1 leaderelection.go:271] successfully acquired lease kserve/kserve-controller-manager-leader-lock
{"level":"info","ts":"2026-06-24T09:43:41Z","msg":"Starting EventSource","controller":"inferenceservice","controllerGroup":"serving.kserve.io","controllerKind":"InferenceService","source":"kind source: *v1beta1.InferenceService"}
{"level":"info","ts":"2026-06-24T09:43:41Z","msg":"Starting EventSource","controller":"inferenceservice","controllerGroup":"serving.kserve.io","controllerKind":"InferenceService","source":"kind source: *v1.Deployment"}
{"level":"info","ts":"2026-06-24T09:43:41Z","msg":"Starting EventSource","controller":"inferenceservice","controllerGroup":"serving.kserve.io","controllerKind":"InferenceService","source":"kind source: *v1.Service"}
{"level":"info","ts":"2026-06-24T09:43:41Z","msg":"Starting EventSource","controller":"inferenceservice","controllerGroup":"serving.kserve.io","controllerKind":"InferenceService","source":"kind source: *v1.Ingress"}
{"level":"info","ts":"2026-06-24T09:43:41Z","msg":"Starting EventSource","controller":"inferenceservice","controllerGroup":"serving.kserve.io","controllerKind":"InferenceService","source":"kind source: *v1alpha1.ServingRuntime"}
{"level":"info","ts":"2026-06-24T09:43:41Z","msg":"Starting EventSource","controller":"inferenceservice","controllerGroup":"serving.kserve.io","controllerKind":"InferenceService","source":"kind source: *v1alpha1.ClusterServingRuntime"}
{"level":"info","ts":"2026-06-24T09:43:41Z","msg":"Starting Controller","controller":"inferenceservice","controllerGroup":"serving.kserve.io","controllerKind":"InferenceService"}
{"level":"info","ts":"2026-06-24T09:43:41Z","msg":"Starting EventSource","controller":"inferencegraph","controllerGroup":"serving.kserve.io","controllerKind":"InferenceGraph","source":"kind source: *v1alpha1.InferenceGraph"}
{"level":"info","ts":"2026-06-24T09:43:41Z","msg":"Starting EventSource","controller":"inferencegraph","controllerGroup":"serving.kserve.io","controllerKind":"InferenceGraph","source":"kind source: *v1.Deployment"}
{"level":"info","ts":"2026-06-24T09:43:41Z","msg":"Starting Controller","controller":"inferencegraph","controllerGroup":"serving.kserve.io","controllerKind":"InferenceGraph"}
{"level":"info","ts":"2026-06-24T09:43:41Z","msg":"Starting EventSource","controller":"trainedmodel","controllerGroup":"serving.kserve.io","controllerKind":"TrainedModel","source":"kind source: *v1alpha1.TrainedModel"}
{"level":"info","ts":"2026-06-24T09:43:41Z","msg":"Starting Controller","controller":"trainedmodel","controllerGroup":"serving.kserve.io","controllerKind":"TrainedModel"}
{"level":"info","ts":"2026-06-24T09:43:41Z","msg":"Starting workers","controller":"trainedmodel","controllerGroup":"serving.kserve.io","controllerKind":"TrainedModel","worker count":1}
{"level":"info","ts":"2026-06-24T09:43:42Z","msg":"Starting workers","controller":"inferenceservice","controllerGroup":"serving.kserve.io","controllerKind":"InferenceService","worker count":1}
{"level":"info","ts":"2026-06-24T09:43:42Z","msg":"Starting workers","controller":"inferencegraph","controllerGroup":"serving.kserve.io","controllerKind":"InferenceGraph","worker count":1}
{"level":"info","ts":"2026-06-25T12:38:03Z","logger":"inferenceservice-v1beta1-mutating-webhook","msg":"Defaulting InferenceService","namespace":"intent","isvc":{"model":{"modelFormat":{"name":"sklearn"},"storageUri":"https://github.com/hardik-pandya/intent-classifier-model/releases/download/v1.0/intent_model.pkl","name":"","resources":{"limits":{"cpu":"1","memory":"1Gi"},"requests":{"cpu":"100m","memory":"512Mi"}}}}}
{"level":"info","ts":"2026-06-25T12:38:03Z","logger":"inferenceservice-v1beta1-validation-webhook","msg":"validate create","name":"intent-classifier"}
{"level":"info","ts":"2026-06-25T12:38:03Z","logger":"inferenceservice-v1beta1-validation-webhook","msg":"Incoming predictor struct","predictor":{"model":{"modelFormat":{"name":"sklearn"},"storageUri":"https://github.com/hardik-pandya/intent-classifier-model/releases/download/v1.0/intent_model.pkl","name":"","resources":{"limits":{"cpu":"1","memory":"1Gi"},"requests":{"cpu":"100m","memory":"512Mi"}}}}}
{"level":"info","ts":"2026-06-25T12:38:03Z","logger":"v1beta1Controllers.InferenceService","msg":"Inference service deployment mode ","deployment mode ":"Standard"}
{"level":"info","ts":"2026-06-25T12:38:03Z","logger":"inferenceservice-v1beta1-mutating-webhook","msg":"Defaulting InferenceService","namespace":"intent","isvc":{"model":{"modelFormat":{"name":"sklearn"},"storageUri":"https://github.com/hardik-pandya/intent-classifier-model/releases/download/v1.0/intent_model.pkl","name":"","resources":{"limits":{"cpu":"1","memory":"1Gi"},"requests":{"cpu":"100m","memory":"512Mi"}}}}}
{"level":"info","ts":"2026-06-25T12:38:03Z","logger":"inferenceservice-v1beta1-validation-webhook","msg":"validate update","name":"intent-classifier"}
{"level":"info","ts":"2026-06-25T12:38:03Z","logger":"inferenceservice-v1beta1-validation-webhook","msg":"Incoming predictor struct","predictor":{"model":{"modelFormat":{"name":"sklearn"},"storageUri":"https://github.com/hardik-pandya/intent-classifier-model/releases/download/v1.0/intent_model.pkl","name":"","resources":{"limits":{"cpu":"1","memory":"1Gi"},"requests":{"cpu":"100m","memory":"512Mi"}}}}}
{"level":"info","ts":"2026-06-25T12:38:03Z","logger":"KubeAPIWarningLogger","msg":"metadata.finalizers: \"inferenceservice.finalizers\": prefer a domain-qualified finalizer name including a path (/) to avoid accidental conflicts with other finalizer writers"}
{"level":"info","ts":"2026-06-25T12:38:03Z","logger":"v1beta1Controllers.InferenceService","msg":"Reconciling inference service","apiVersion":"serving.kserve.io/v1beta1","isvc":"intent-classifier"}
{"level":"info","ts":"2026-06-25T12:38:03Z","logger":"CaBundleConfigMapReconciler","msg":"Reconciling CaBundleConfigMap","namespace":"intent"}
{"level":"info","ts":"2026-06-25T12:38:03Z","logger":"PredictorReconciler","msg":"Resolved container","container":"nil","podSpec":{"containers":[{"name":"kserve-container","image":"kserve/sklearnserver:v0.16.0","args":["--model_name=intent-classifier","--model_dir=/mnt/models","--http_port=8080"],"resources":{"limits":{"cpu":"1","memory":"1Gi"},"requests":{"cpu":"100m","memory":"512Mi"}},"securityContext":{"capabilities":{"drop":["ALL"]},"privileged":false,"runAsNonRoot":true,"allowPrivilegeEscalation":false}}]}}
{"level":"info","ts":"2026-06-25T12:38:03Z","logger":"DeploymentReconciler","msg":"deployment reconcile","checkResult":0,"err":null}
{"level":"info","ts":"2026-06-25T12:38:03Z","logger":"ServiceReconciler","msg":"service reconcile","checkResult":0,"err":null}
{"level":"info","ts":"2026-06-25T12:38:03Z","logger":"kserve-pod-mutator-webhook","msg":"The Inference Service does not contain a logging spec. The global ConfigMap will be used as the logger configuration","name":"intent-classifier","namespace":"intent"}
{"level":"info","ts":"2026-06-25T12:38:03Z","logger":"kserve-pod-mutator-webhook","msg":"getLoggerConfig processing configuration","loggerConfig":{"image":"kserve/agent:v0.16.0","cpuRequest":"100m","cpuLimit":"1","memoryRequest":"100Mi","memoryLimit":"1Gi","defaultUrl":"http://default-broker","caBundle":"","caCertFile":"","tlsSkipVerify":false,"storage":null}}
{"level":"info","ts":"2026-06-25T12:38:03Z","logger":"HPAReconciler","msg":"HorizontalPodAutoscaler reconcile","checkResult":0,"err":null}
{"level":"info","ts":"2026-06-25T12:38:03Z","logger":"kserve-pod-mutator-webhook","msg":"The Inference Service does not contain a logging spec. The global ConfigMap will be used as the logger configuration","name":"intent-classifier","namespace":"intent"}
{"level":"info","ts":"2026-06-25T12:38:03Z","logger":"kserve-pod-mutator-webhook","msg":"getLoggerConfig processing configuration","loggerConfig":{"image":"kserve/agent:v0.16.0","cpuRequest":"100m","cpuLimit":"1","memoryRequest":"100Mi","memoryLimit":"1Gi","defaultUrl":"http://default-broker","caBundle":"","caCertFile":"","tlsSkipVerify":false,"storage":null}}
{"level":"info","ts":"2026-06-25T12:38:03Z","logger":"v1beta1Controllers.InferenceService","msg":"Inference service deployment mode ","deployment mode ":"Standard"}
{"level":"info","ts":"2026-06-25T12:38:03Z","logger":"v1beta1Controllers.InferenceService","msg":"Reconciling inference service","apiVersion":"serving.kserve.io/v1beta1","isvc":"intent-classifier"}
{"level":"info","ts":"2026-06-25T12:38:03Z","logger":"CaBundleConfigMapReconciler","msg":"Reconciling CaBundleConfigMap","namespace":"intent"}
{"level":"info","ts":"2026-06-25T12:38:03Z","logger":"PredictorReconciler","msg":"Resolved container","container":"nil","podSpec":{"containers":[{"name":"kserve-container","image":"kserve/sklearnserver:v0.16.0","args":["--model_name=intent-classifier","--model_dir=/mnt/models","--http_port=8080"],"resources":{"limits":{"cpu":"1","memory":"1Gi"},"requests":{"cpu":"100m","memory":"512Mi"}},"securityContext":{"capabilities":{"drop":["ALL"]},"privileged":false,"runAsNonRoot":true,"allowPrivilegeEscalation":false}}]}}
{"level":"info","ts":"2026-06-25T12:38:04Z","logger":"DeploymentReconciler","msg":"deployment reconcile","checkResult":2,"err":null}
{"level":"info","ts":"2026-06-25T12:38:04Z","logger":"ServiceReconciler","msg":"service reconcile","checkResult":2,"err":null}
{"level":"info","ts":"2026-06-25T12:38:04Z","logger":"HPAReconciler","msg":"HorizontalPodAutoscaler reconcile","checkResult":1,"err":null}
{"level":"info","ts":"2026-06-25T12:38:04Z","logger":"v1beta1Controllers.InferenceService","msg":"Inference service deployment mode ","deployment mode ":"Standard"}
{"level":"info","ts":"2026-06-25T12:38:04Z","logger":"v1beta1Controllers.InferenceService","msg":"Reconciling inference service","apiVersion":"serving.kserve.io/v1beta1","isvc":"intent-classifier"}
{"level":"info","ts":"2026-06-25T12:38:04Z","logger":"CaBundleConfigMapReconciler","msg":"Reconciling CaBundleConfigMap","namespace":"intent"}
{"level":"info","ts":"2026-06-25T12:38:04Z","logger":"PredictorReconciler","msg":"Resolved container","container":"nil","podSpec":{"containers":[{"name":"kserve-container","image":"kserve/sklearnserver:v0.16.0","args":["--model_name=intent-classifier","--model_dir=/mnt/models","--http_port=8080"],"resources":{"limits":{"cpu":"1","memory":"1Gi"},"requests":{"cpu":"100m","memory":"512Mi"}},"securityContext":{"capabilities":{"drop":["ALL"]},"privileged":false,"runAsNonRoot":true,"allowPrivilegeEscalation":false}}]}}
