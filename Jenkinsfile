pipeline {
    agent {
        label 'python'
    }

    options {
        disableConcurrentBuilds()
        skipDefaultCheckout(true)
        timeout(time: 60, unit: 'MINUTES')
        timestamps()
    }

    stages {
        stage('Checkout') {
            steps {
                deleteDir()
                checkout scm
            }
        }

        stage('Install dependencies') {
            steps {
                sh '''
                    set -eu
                    python3 --version
                    python3 -m venv .ci-venv
                    .ci-venv/bin/python -m pip install --no-cache-dir \
                        -r backend/requirements-dev.txt
                '''
            }
        }

        stage('Unit tests') {
            steps {
                sh '.ci-venv/bin/python -m pytest --junitxml=junit.xml'
            }
        }

        stage('OWASP Dependency-Check') {
            steps {
                withCredentials([string(credentialsId: 'nvd-api-key', variable: 'NVD_API_KEY')]) {
                    catchError(buildResult: 'FAILURE', stageResult: 'FAILURE', catchInterruptions: false) {
                        sh '''
                            set +x
                            set -eu
                            mkdir -p reports/dependency-check
                            site_packages="$(.ci-venv/bin/python -c 'import sysconfig; print(sysconfig.get_paths()["purelib"])')"
                            test -d "$site_packages"
                            metadata_dir="$WORKSPACE/.ci-dependency-metadata"
                            mkdir -p "$metadata_dir"
                            python3 - "$site_packages" "$metadata_dir" <<'PY'
from pathlib import Path
import shutil
import sys

site_packages, metadata_dir = map(Path, sys.argv[1:])
metadata_files = [
    path
    for path in site_packages.rglob("METADATA")
    if path.parent.name.endswith(".dist-info")
]
metadata_files.extend(
    path
    for path in site_packages.rglob("PKG-INFO")
    if path.parent.name.endswith(".egg-info")
)

if not metadata_files:
    raise SystemExit("No installed Python package metadata was found.")

for metadata_file in metadata_files:
    destination = metadata_dir / metadata_file.relative_to(site_packages)
    destination.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(metadata_file, destination)

print(f"Staged {len(metadata_files)} installed Python package metadata files.")
PY
                            JAVA_TOOL_OPTIONS="-Xmx1g -XX:ActiveProcessorCount=1" \
                                dependency-check.sh \
                                    --enableExperimental \
                                    --nvdApiKey "$NVD_API_KEY" \
                                    --project employee-management-devsecops \
                                    --scan "$metadata_dir" \
                                    --data "$DEPENDENCY_CHECK_DATA" \
                                    --suppression security/dependency-check-suppressions.xml \
                                    --format HTML \
                                    --format JSON \
                                    --failOnCVSS 7.0 \
                                    --out reports/dependency-check
                            python3 -c 'import json; from pathlib import Path; \
                                dependencies = json.loads(Path("reports/dependency-check/dependency-check-report.json").read_text()).get("dependencies", []); \
                                assert dependencies, "Dependency-Check found no installed Python package metadata."; \
                                print(f"Dependency-Check analyzed {len(dependencies)} installed package records.")'
                        '''
                    }
                }
            }
        }

        stage('Trivy filesystem scan') {
            steps {
                catchError(buildResult: 'FAILURE', stageResult: 'FAILURE', catchInterruptions: false) {
                    sh '''
                        set -eu
                        mkdir -p reports
                        trivy fs \
                            --cache-dir "$TRIVY_CACHE_DIR" \
                            --scanners vuln,misconfig \
                            --severity HIGH,CRITICAL \
                            --exit-code 1 \
                            --format json \
                            --output reports/trivy-fs.json \
                            --skip-dirs .git \
                            .
                    '''
                }
            }
        }
    }

    post {
        always {
            junit testResults: 'junit.xml', allowEmptyResults: true
            archiveArtifacts artifacts: 'reports/**', allowEmptyArchive: true
        }
        cleanup {
            deleteDir()
        }
    }
}
