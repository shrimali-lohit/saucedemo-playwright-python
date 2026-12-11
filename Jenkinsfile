
pipeline {
    agent any

    options {
        timestamps()
    }

    stages {
        stage('Check Python') {
            steps {
                bat 'python --version'
            }
        }

        stage('Create Virtual Environment') {
            steps {
                bat '''
                    if not exist .venv python -m venv .venv
                '''
            }
        }

        stage('Install Dependencies') {
            steps {
                bat '''
                    .venv\\Scripts\\python -m pip install --upgrade pip
                    .venv\\Scripts\\python -m pip install -r requirements.txt
                '''
            }
        }

        stage('Install Playwright Browser') {
            steps {
                bat '''
                    .venv\\Scripts\\python -m playwright install chromium
                '''
            }
        }

        stage('Run Pytest Automation') {
            steps {
                bat '''
                    .venv\\Scripts\\python -m pytest -v
                '''
            }
        }
    }

    post {
        always {
            echo 'SauceDemo Automation Execution Completed'
        }
    }
}
