pipeline {
    agent any

    environment {
        // Adjust these to your environment (non-secrets)
        BITBUCKET_OAUTH_TOKEN_CREDENTIALS = 'bitbucket-build-oauth-token-secret' // Credentials ID for Bitbucket OAuth token
        BITBUCKET_CHECKOUT_CREDENTIALS    = 'bitbucket-app-password' 
        BITBUCKET_REPO_URL                = 'https://muthukumarsadhasivam@bitbucket.org/photonint/phtnai-middleware-core.git' // Bitbucket repo URL
        REPO_NAME                         = 'phtnai-middleware-core'   // Define repo slug as an environment variable
        AZURE_CONFIG_DIR                  = "${WORKSPACE}/.azure-cli"   // keep az tokens with the job
        AZURE_RESOURCE_GROUP              = 'Gsk-Poc'   // e.g., rg-demo-aca
        CONTAINER_APP_NAME                = 'phtnai-middleware-dev'                  // existing ACA app
        AZURE_ACR_NAME                    = 'gskairegistry'              // your ACR
        IMAGE_REPO                        = 'phtnai-middleware-core'                // ACR repository name
        BRANCH_NAME                       = 'develop'
        IMAGE_TAG                         = "${env.BRANCH_NAME}-${env.GIT_COMMIT?.take(7) ?: env.BUILD_NUMBER}"
    }

    options { timestamps() }

    stages {
        stage('BitBucket Checkout') {
            steps {
                script {
                    try {
                        // Checkout the code from Bitbucket using the environment variable for the repo and branch name
                        checkout([$class: 'GitSCM', 
                            branches: [[name: "*/${env.BRANCH_NAME}"]], // Using the BRANCH_NAME variable for branch name
                            userRemoteConfigs: [[
                                url: env.BITBUCKET_REPO_URL,  // Using the BITBUCKET_REPO_URL env variable
                                credentialsId: env.BITBUCKET_CHECKOUT_CREDENTIALS  // Using the BITBUCKET_CHECKOUT_CREDENTIALS env variable
                            ]],
                        ])
                        // Get the commit SHA
                        def commitSha = sh(script: "git rev-parse --short HEAD", returnStdout: true).trim()
                        
                        // Set the build name to the commit SHA
                        currentBuild.displayName = commitSha
                    } catch (Exception e) {
                        error "Checkout failed: ${e.message}"
                    }
                }
            }
        }

        stage('Azure Login') {
            steps {
                withCredentials([string(credentialsId: 'azure-credentials-json', variable: 'AZ_CREDS_JSON')]) {
                sh '''#!/usr/bin/env bash
            set -Eeuo pipefail

            mkdir -p "$AZURE_CONFIG_DIR" && chmod 700 "$AZURE_CONFIG_DIR"

            command -v az >/dev/null 2>&1 || { echo "Azure CLI (az) not found"; exit 1; }
            command -v jq >/dev/null 2>&1 || { echo "jq not found"; exit 1; }

            # Parse without printing secrets
            CLIENT_ID=$(jq -er .clientId <<<"$AZ_CREDS_JSON")
            CLIENT_SECRET=$(jq -er .clientSecret <<<"$AZ_CREDS_JSON")
            TENANT_ID=$(jq -er .tenantId <<<"$AZ_CREDS_JSON")
            SUBSCRIPTION_ID=$(jq -er .subscriptionId <<<"$AZ_CREDS_JSON")

            # Login (masked)
            az logout || true
            az login --only-show-errors --service-principal \
            -u "$CLIENT_ID" -p "$CLIENT_SECRET" --tenant "$TENANT_ID"
            az account set --subscription "$SUBSCRIPTION_ID"

            echo "[verify] Azure login successful. Subscription context:"
            az account show --only-show-errors -o table
            '''
                }
            }
        }


        stage('ACR Login Server') {
            steps {
                sh '''#!/usr/bin/env bash
            set -Eeuo pipefail

            # Confirm we still have an active session with the same config dir
            az account show >/dev/null 2>&1 || { echo "No active Azure CLI session. Ensure Azure Login stage ran successfully."; exit 1; }

            ACR_LOGIN_SERVER=$(az acr show -n "$AZURE_ACR_NAME" --query loginServer -o tsv)
            echo "ACR login server: $ACR_LOGIN_SERVER"
            printf 'ACR_LOGIN_SERVER=%s\n' "$ACR_LOGIN_SERVER" > .acr_env
            '''
            }
        }

        stage('Docker Build') {
            steps {
                sh '''#!/bin/bash
            set -Eeuo pipefail

            # Load ACR login server resolved earlier
            source ./.acr_env

            FULL_IMAGE="${ACR_LOGIN_SERVER}/${IMAGE_REPO}:${IMAGE_TAG}"
            echo "Building local image: ${FULL_IMAGE}"

            # Build locally
            docker build -t "${FULL_IMAGE}" .

            # Persist for next stages
            echo "FULL_IMAGE=${FULL_IMAGE}" > .img_env
            '''
            }
        }

        stage('Push to ACR') {
            steps {
                sh '''#!/bin/bash
            set -Eeuo pipefail

            source ./.img_env

            # Authenticate Docker to ACR using Azure CLI (no admin creds needed; requires AcrPush on the SP)
            az acr login -n "$AZURE_ACR_NAME"

            # Push the image
            echo "Pushing ${FULL_IMAGE}"
            docker push "${FULL_IMAGE}"

            echo "Pushed: ${FULL_IMAGE}"
            '''
            }
        }

        stage('Deploy to Azure Container Apps') {
            steps {
                sh '''
            set -eu
            . ./.img_env
            az containerapp update -g rg-phtnai-dev -n "$CONTAINER_APP_NAME" --image "$FULL_IMAGE"
            echo "Deployed ${FULL_IMAGE} to ${CONTAINER_APP_NAME}"
            '''
            }
        }

        stage('Show App URL') {
            steps {
                sh '''#!/bin/bash
            set -Eeuo pipefail

            APP_URL=$(az containerapp show \
            -g rg-phtnai-dev \
            -n "$CONTAINER_APP_NAME" \
            --query 'properties.configuration.ingress.fqdn' -o tsv)

            echo "Application URL: https://$APP_URL"
            '''
            }
        }
    }

    post {
        always {
            script {
                try {
                    // Step 1: Post build status to Bitbucket using environment variables
                    def commitSha   = sh(script: "git rev-parse --short HEAD", returnStdout: true).trim()
                    def buildState  = (currentBuild.result == 'SUCCESS') ? 'SUCCESSFUL' : 'FAILED'
                    def buildNumber = currentBuild.number
                    def buildUrl    = env.BUILD_URL
                    def description = buildState == 'SUCCESSFUL' ? 'Build succeeded' : 'Build failed'
    
                    // Convert duration to seconds
                    def duration = currentBuild.duration / 1000 // Convert milliseconds to seconds
                    def durationInSeconds = duration.toInteger() // Ensure it's an integer value
                    def name = "Jenkins Build #${commitSha}"
    
                    // Debugging output to check the duration and other variables
                    echo "Build State: ${buildState}"
                    echo "Duration (seconds): ${durationInSeconds}"
    
                    // Post build status to Bitbucket using the updated parameters
                    withCredentials([string(credentialsId: env.BITBUCKET_OAUTH_TOKEN_CREDENTIALS, variable: 'OAUTH_TOKEN')]) {
                        bitbucketStatusNotify(
                            buildState: buildState,           // SUCCESSFUL, FAILED, INPROGRESS, etc.
                            buildDescription: description,    // Description of the build status
                            buildKey: commitSha,              // Use commitSha as the unique key
                            buildName: "Build #${commitSha}", // Use commitSha as the build name
                            commitId: commitSha,              // The commit ID
                            credentialsId: env.BITBUCKET_OAUTH_TOKEN_CREDENTIALS, // The OAuth credentials for Bitbucket
                            repoSlug: env.REPO_SLUG           // Using the repoSlug environment variable
                        )
                    }
                } catch (Exception e) {
                    // Log the error but don't fail the pipeline
                    echo "Error posting status to Bitbucket: ${e.message}"
                }
            }
        }
    }
}