pipeline {
  agent any
  stages {
    stage('ChangelogLint') {
      steps { sh 'pip install -e . pytest && pytest -q' }
    }
  }
}
