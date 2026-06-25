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


## 3. Install KServer Controller
helm install kserve oci://ghcr.io/kserve/charts/kserve \
  --version v0.16.0 \
  -n kserve \
  --set kserve.controller.deploymentMode=RawDeployment \
  --wait