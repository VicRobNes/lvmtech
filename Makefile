.PHONY: setup verify vms bq-datasets alloydb-clusters buckets apis whoami sample

# Run the full GCP setup
# Usage: make setup PROJECT=my-project-id
setup:
	@bash setup.sh $(PROJECT)

# Verify all GCP access is working
verify:
	@echo "=== GCP Access Verification ==="
	@echo -n "Account: " && gcloud config get account
	@echo -n "Project: " && gcloud config get project
	@echo ""
	@echo "Compute Engine:" && gcloud compute regions list --limit=1 && echo "  OK"
	@echo "BigQuery:" && bq ls && echo "  OK"
	@echo "APIs enabled:" && gcloud services list --enabled --format="value(name)" | wc -l

# Show current auth info
whoami:
	@gcloud auth list
	@echo ""
	@gcloud config get project

# List Compute Engine VMs
vms:
	@gcloud compute instances list

# List BigQuery datasets
bq-datasets:
	@bq ls

# List AlloyDB clusters (default region: us-central1)
alloydb-clusters:
	@gcloud alloydb clusters list --region=$(or $(REGION),us-central1)

# List Cloud Storage buckets
buckets:
	@gsutil ls

# List enabled APIs
apis:
	@gcloud services list --enabled --format="table(name, title)"

# Regenerate the sample flight-record image
sample:
	@python samples/flight_record_ac992.py
