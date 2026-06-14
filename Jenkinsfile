pipeline {
  agent any

  stages {
    stage('Backend Test') {
      steps {
        dir('backend') {
          sh 'python3 -m venv .venv'
          sh '. .venv/bin/activate && pip install -r requirements.txt'
          sh '. .venv/bin/activate && python -m compileall app'
        }
      }
    }

    stage('Frontend Build Test') {
      steps {
        dir('frontend') {
          sh 'npm ci'
          sh 'npm run build'
        }
      }
    }

    stage('Docker Config Test') {
      steps {
        sh 'docker compose -f docker-compose.aws.yml config'
      }
    }
  }
}
