pipeline {
    agent {
        label 'python'
    }

    options {
        disableConcurrentBuilds()
        skipDefaultCheckout(true)
        timeout(time: 20, unit: 'MINUTES')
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
    }

    post {
        always {
            junit testResults: 'junit.xml', allowEmptyResults: true
        }
        cleanup {
            deleteDir()
        }
    }
}
