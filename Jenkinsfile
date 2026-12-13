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
                            JAVA_TOOL_OPTIONS="-Xmx1g -XX:ActiveProcessorCount=1" \
                                dependency-check.sh \
                                    --enableExperimental \
                                    --nvdApiKey "$NVD_API_KEY" \
                                    --project employee-management-devsecops \
                                    --scan "$site_packages" \
                                    --data "$DEPENDENCY_CHECK_DATA" \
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
