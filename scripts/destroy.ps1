# Tear down every Azure resource created for the graded deployment (after grading).
# This deletes the whole resource group: VM, disk, public IP, NSG, VNet
# (PostgreSQL 16 runs as a container on the VM, so no managed database remains).
param(
  [string]$ResourceGroup = "rg-myphotox-prod"
)

Write-Host "Deleting resource group '$ResourceGroup' ..."
az group delete --name $ResourceGroup --yes --no-wait
Write-Host "Delete requested (runs asynchronously). Verify with: az group show -n $ResourceGroup"
