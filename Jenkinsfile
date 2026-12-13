pipeline{
    agent any

    stages{
        stage("Setup"){
            steps{
                sh"""
                    python3 -m venv .venv
                    . .venv/bin/activate
                    pip install -r requirements.txt
                """
            }
        }
        stage("Test"){
            steps{
                sh"""
                    . .venv/bin/activate
                    python manage.py test
                """
            }
        }
        stage('Docs') {
            steps {
                sh '''
                    . .venv/bin/activate
                    mkdocs build
                    python -c "import shutil; shutil.make_archive('docs-site', 'zip', 'site')"
                '''
            }
            post {
                success {
                    archiveArtifacts artifacts: 'docs-site.zip'
                }
            }
        }
    }
}