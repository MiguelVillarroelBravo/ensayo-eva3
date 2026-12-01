pipeline {
  agent any
  stages {
    stage('Build') {
      steps {
        sh 'python3 -m venv venv'
        sh '. venv/bin/activate && pip install -r requirements.txt'
      }
    }
    stage('Test') {
      steps {
        catchError(buildResult: 'UNSTABLE', stageResult: 'FAILURE') {
          sh '. venv/bin/activate && pytest -v'
        }
      }
    }
    stage('Dependency Check') {
      steps {
        sh '. venv/bin/activate && pip install pip-audit && pip-audit -r requirements.txt || true'
      }
    }
    stage('Deploy') {
      steps {
        sh 'docker build -t appsegura .'
        sh 'docker rm -f appsegura || true'
        sh 'docker run -d --name appsegura --network devsecops -p 5000:5000 appsegura'
        sh 'sleep 5'
      }
    }
    stage('Security Scan ZAP') {
      steps {
        sh 'docker rm -f zap || true'
        sh 'docker volume rm -f zapwrk || true'
        sh 'docker volume create zapwrk'
        sh 'docker run -u root --name zap --network devsecops -v zapwrk:/zap/wrk ghcr.io/zaproxy/zaproxy:stable zap-full-scan.py -t "http://appsegura:5000/?input=hola" -r zap_report.html -I || true'
        sh 'docker cp zap:/zap/wrk/zap_report.html . || true'
        sh 'docker rm -f zap || true'
      }
    }
  }
  post {
    always { archiveArtifacts artifacts: 'zap_report.html', allowEmptyArchive: true }
  }
}
