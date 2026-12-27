- There are archtypes of Cloud deployment. 
1. Traditional Cloud Servers (IaaS - Infrastructure as a service) basically there was virtual servers, storage and networking over the internet. And users rented these services from a cloud provider instead of buying and maintaining physical hardware. 
2. Platform as Service (PaaS) - We write some code to do the application, some business logic or functionality and then everything else is handled by a platform responsible for taking this code and dealing with everygthing else to put it online, live on the internet. This is what i did with vercel. I just wrote the .JSON file and vercel dealt with everything else. 
3. Container as a Service (CaaS) - This is where the app is packaged up into a Docker image And then the service takes care of the rest. That is what is done with AWS appRunner. 
4. Container Orchestration - Here not one container but a large number of containers need to be managed which all need to collaborate with each other in some way. We want to restart, manage, scale and basically orchestrate them and running this whole infrastructure on cloud. This is a pro approach for large scale companies / applications. 
5. Serverless Functions (FaaS) - We just write one particular function {This could be like a route to call or a particular fast API server} and it will run on demand. When a web request comes in which needs to use this function, a server will be spun up and it will run and then it will shut down later. Its flexible in terms of being able to scale effectively and also in terms of pricing because we only have to pay for thw CPU we are using. 

{Lambda is the name of AWS product for calling functions in the cloud}

* Amazon S3 - Simple Storage Service [Its like having a shared drive that we can access for our software. Its organised into things called Buckets and an S3 Bucket.]
* Lambda is the individual functions we are running on the cloud. 
* AWS CloudFront is a service which delivers the website's content faster by storing copies of it in servers local to the user no matter where the user is. When we work with CloudFront it is called making CloudFront distribution. It refers to being able to take assets associated with the app and being able to distribute them all over the world 
* Amazon API Gateway is a service which acts as the middleman between the application and backend services, managing API requests and responses. 
* AWS Amazon Bedrock - its an AWS service which lets us access and use different AI models to build AI powered applications. So it allows to add AI features like Chatbots, text generation etc to the applications without having to build AI models for these from scratch. 

- So first i Learnt how to build and deploy an application on Cloud - the SaaS application 
Next im going to use this knowledge to build more advanced AI powered applications with additional AWS Services.

- I will build and deploy my own AI digital twin - a conversational AI which will be able to interact with users on my behalf. 
--> This time instead of the Pages router mode of Next.js instead this time im goping to use the modern app router. In pages router there was a directory called pages and every file inside pages became a URL that the outside world could hit. App router is for more robust applicationd where there is an apps directory - here there is a file called pages.tsx which is the root and then there is a separate subdirectory for every other page whereas in the pages router there was a separate typescript file for every web page. 

- The next thing was setting up the environment. So i made a requirements file for installing the python packages that i will be depending on within the backend directory. I also created a .env file here and i put my groq api key as well as CORS_ORIGIN. 
        *My project has two servers - a frontend (Next.js): http://localhost:3000 and backend (FastAPI): http://127.0.0.1:8000 
        *Basically when the frontend sends a request to the backend the browser checks whether the backend allows the frontend to communicate with it. 
        *So the CORS_ORIGIN tells the FastAPI backend which frontend website is allowed to communicate with it 

- Next i made a new file inside the backend named me.txt which contains a short description of who I am. 
- Next i created the Server.py file in the backend directory to create the backend using FastAPI and Groq. I configured CORS to get the address of the frontend from the environment variables and then i connected the application to Groq using the Groq API key. I later updated this code to also make the AI digital twin have memroy of the conversations. So i created a memory folder/directory where the application will store conversation histories. I also created two memory functions. The first one is to load previous conversations - so it will find the JSON file belonging to a particular session, read messages from that file and return the conversation history. And the second one is for saving conversations - so it takes the updated conversations and stores them in JSON files. 

The code essentially has three major responsibilities: 
1. Personality - so it makes the AI respond according to the information in me.txt 
2. Intelligence - It uses Groq to generate AI responses. 
3. Memory - It saves and retrieves previous conversations so that the AI can maintain context. 

-- Next i created a new folder called components and made a file called twin.tsx 

Now for day2 
First i created a new folder called data inside backend So that instead of putting all the persnal information directly inside python code, it can be organised safely in separate files. So its now easier for me to change or update the information without having to change the code. So I created three files inside data - facts to store the basic information (in JSON format so that information could be stored using key-value pairs), summary.txt for basic summary about my background, style.txt to tell AI the communication style i need it to have. I also added my linkedin profile pdf into this data folder so that instead of having to manually tyoe all the information igt has in the python code the program can directly extract the info from the pdf. 

Next i created a python file called resources inside backend to collect all the information from the personal data files. 

Then a created another python file inside backend called context which would make all this collected information into instructions for the AI. 
I updated the requirements file to include boto3 which connects pythonn to AWS services, pypdf to read pdf files, mangum to connect FastAPI with AWS Lambda {Because basically FastAPI applications normally run using uvicorn but AWS Lambda has a different execution system so Mangum acts as a bridge to allow the FastAPI application to run through Lambda}

-> Then i updated server.py file for AWS. SO first of all how i want my system to work is : 

Frontend -- Next. js is where the user will type the message ---> HTTP request ---> Backend -- FastAPI (Server.py) will process the messages and manage conversations ---> Now this backend is connected to two things:
1. Backend receives the conversation history so the S3 -- memory storage stores previous conversation 
2. Backend also communicates with the AI model Groq which generates the chatbot's answer. 

So first of all i integrated AWS using boto3 which allows python to communicate with AWS service such as S3. 
*NExt i updated the CORS configuration allowed origins and HTTP methods so that the deployed frontend can communicate with the backend So basically earlier the frontend and backend were running locally so after deployment the frontend and backend have AWS URLs. But CORS is not authentication it does not prove that the user can communicate with my chatbot. 
*Next so the chatbot already received messages from the frontend and returned AI responses but the updated backend needs a clearly defined structure for requests and responses including conversation identification. So now the code has been changed to expect a message but optionally a session ID and returns the response with the session ID/unique conversation number. I did this so that the backend can identify which conversation a message belongs to. 
*Previously my backend loaded the conversation history from local JSON files but it couldnt retrieve that conversation from S3. So next i modified load_conversation() to support both local storage as well as S3. So now the backend can retrieve previous conversations from either location. So now the deployed lambda backend could retrieve conversation history from S3 rather than depending on files stored on our computer.
*save_conversation() was also modified to support S3 because apart from retrieving old conversation we also need to save new conversations 
*/chat endpoint was updated - previously the chatbot used local JSON files for conversation memory so /chat was updated to use the new S3 loading and saving functions. So now it can retrieve previous messages, sends conversation context to AI, saves new messages in AI and returns the response. {only the last 10 messages are sent to AI although more can remain saved}. 
*Adding /conversation/{session_id} - Before conversation history could be retieved internally through /chat, but there was no separate endpoint for it. I added /conversation/{session_id}. But now we can retrieve a specific conversation using its session ID.
*I created lambda_handler.py - Intially FastAPI ran locally using uvicorn so i created lambda_handler.py and added mangum. Mangum connects the existing FastAPI application to AWS lambda. and lambda needs a compatible handler to invoke FastaPI without running it through the usual local uvicorn command. 
*So next i configured the lambda handler - initially the backend was started manually using uvicorn so i changed and set the AWS lambda handler to lambda_handler.handler. So now AWS knows which file and handler to invoke. This was done becuase now API gateway requests can reach and execute our FastAPI application through Lambda. 

Next i had to prepare AWS to host my application. In AWS i created an iam user group [IAM user group is basically a collection of AWS users who share the same permission. So instead of giving each user permission separately, they are just given to the group and all the members automatically get those permissions.] I created one called TwinAccess and attached policies which grant access to Lambda, S3, API Gateway, Cloudfront, IAM and DynamoDB. I then added my existing IAM user aiengineer to the group so that it automatically receives the permissions attached to the group. 

Next was preparing deploy.py in backend - its a python script which prepares backend code for deployment to AWS lambda. It imports modules, makes a fresh lambda-package folder, installs dependencies - basically my computer runs on Windows but AWS Lambda runs on Linux so docker helps install required dependencies or python libraries in a Linux environment compatible with AWS Lambda, then it also copies the backend files server.py, lambda_handler.py, context.py and resources.py into the package. It also copies the data folder containing the personal information files and compresses all of the above into lambda-deployment.zip which is ready for deployment to AWS Lambda. 

= NExt step was deploying the Lambda Function. i created a function named twin-api selecting x86_64 as the architechture (actitechture must match the architechture used to build the deployment package) and python 3.12 as the runtime (runtime is the specific python environment). Then i uploaded lambda-deployment.zip which contains the backend code and dependencies. This could be uploaded directly or through S3. S3 is an alternative for uploading larger deployment packages. Further i configured the handler to lambda_handler.handler --> So lambda_handler is the python file lambda_handler.py and then further .handler is the function inside that file so handler is Mangum(app) - it tells lambda which function to execute. Then i configured the environment variables and increased lambda timeout {Lambda needs time to receive message, retrieve conversation history, contact the AI and save response. Timeout determines how long lambda runs before AWS stops execution}

=Next was creating the S3 bucket to store conversation history and each conversation session is stored as a separate JSON file. S3 provides permanent storage meaning that conversation remain saved even when lambda stops. So S3 is important because it provides durable storage for conversation history across multiple lambda executions. Then again i updated environment variables and gave lambda S3 permissions. This was the memory bucket. I also created a second frontend S3 bucket to store the website files (HTML , CSS , JavaScript, and images) 

=Next i enabled static website hosting on the frontend bucket. I configured index.html which is the default page when someone visits the website and 404.html which is the page displayed when the requested website resource is not found. so now the S3 can serve the static frontend files without requiring a separate web server. 

** Static website hosting - allows S3 to host frontend files such as HTML, CSS, and javascript without running a backend server. **

*The next part was setting up the API gateway - API gateway allows applications to communicate with backend services through HTTP / HTTPS endpoints without directly exposing Lambda. So first i created an HTTP API in Amazon API gateway and connected it to my lambda function twin-api and this connection is called an Integration. 
The next step was configuring routes. Basically a route determines which backend operation should handle a particular HTTP request. 

GET / - Root endpoint
Get /health - checks whether the backend is running. 
POST /chat - sends user messages to the chatbot 

= The next step was configuring stages. Stage is a version / environment of my API. so there are like dev - where we test changes and production - the version used by actual visitors. I selected the $default stage. This is a special stage in API Gateway. It allows the API to work without adding a stage name to the URL. I also enabled auto-deploy. Normally after changing the API route or settings, we need to deploy those settings manually. Auto deploy just automatically apply the changes. 

AWS generated an invoke URL - the invoke URL is the address clients use to send HTTP requests to API gateway. 

Next i configured CORS and tested the API. 

= Next step was building and deploying Frontend - first i had to update the frontend API URL. I replaced the local URL http://localhost:8000/chat {because initially baclend was on localhost:8000 which tells the frontend to send the user's chat message to the backend runnnning on port 8000 on this computer} but when we deploy the project - Now the backend is running on AWS Lambda instead of personal computer. so basically if i had kept localhost:8000 the deployed website will try to contact the visitor's own computer instead of AWS backend. So i replaced it with API gateway /chat URL. 

second i had to configure the Next.js static report. (basically the frontend is built using Next.js which can normally require a running server to handle certain fetaures. But i want to host the frontend on Amazon S3 which serves static files. so i needed to convert the Next.js frontend into Static files) and build static export and uploaded the frontedn to S3. 

= The next part was setting up CloudFront. So first i copied the S3 website endpoint. a website endpoint is the URL through which people can access my website hosted on S3. Now S3 static website endpoints do not directly support HTTPS this is one of the reason i needed CloudFront. Next i created a cloudForont Distribution. So a cloudFront distribution is the configuration which tells cloudfront where the website files are stored, how the visitors can access them, how the requests should be handled, and what content should be cached etc. Cloudfront provides HTTPS with visitors. I waited for it to deploy and uodated the CORS settings. NExt step was invalidating CloudFront Cache. So first of all chaching is basically - CloudFront stores copies of the website files so that it can serve them faster to visitors. But suppose i upload an updated version of index.html on S3. Cloudfront still has the older version cached so visitors might continue seeing the older website. So the solution is Cache invalidation. an invalidation is created using /*. * means all paths, so cloudfront removes the matching cached objects so updated files can be fetched from S3. 

--------------------------------------------------------------------------------------------------------------------------------------------------------------

The next phase was to transition the AI digital Twin application to AWS bedrock and deploy it using AWS services.

The original project used OpenAI. So i first modified the LLm integration to use Groq instead of OpenAI and later migrated the application from Groq to AWS Bedrock using the Nova Lite Model. 

From amongst the different AWS Bedrock models, i chose Nova Lite for the application because it offered a suitable balance of performance and capability for the AI Digital Twin. 

Next I configured the permissions required by the Lambda function to access AWS services - The permissions allowed the backend to communicate with Bedrock, write logs and store conversation history. 

So the next part was modifying the backend to use AWS bedrock instead of Groq. 
I deployed the backend as AWS Lmbda function and also configures the required environment variables. This allowed the deployed lambda function to access bedrock and S3 using the configured AWS permission. I used Amazon S3 to persist conversation history. Now the backend can store session data in JSON files in S3. Each conversation is associated with a session ID and its hisotry is stored using that ID. 

I set USE_S3 to true ensuring that the application used S3 for persistent conversation storage. 

I tested the deployed Lambda function using AWS Lambda test events.

I tested the /health endpoint using the API gateaway and confirmed that the app was healthy, S3 was working and Nova Lite was configured correctly. 

I tested the /chat endpoint by asking the AI to introduce itself. Nova Lite successfully generated a response.

I sent another message using the same session ID and asked the AI to remember my first question. It correctly recalled the message. I also checked S3 and confirmed that the conversation was saved in a JSON file.

These tests confirmed that the AI, AWS Bedrock, and saved conversation memory were all working correctly.

I used Amazon API Gateway to connect the frontend to the Lambda backend through a public URL. I also opened the frontend using CloudFront. The website loaded successfully, and I sent a test message through the chat interface. The AI responded correctly. This confirmed that the complete application was woking. 

Next, I explored AWS CloudWatch to monitor the deployed Lambda function. This allowed me to inspect the execution logs generated by the function.

--------------------------------------------------------------------------------

Before the next phase i had to delete the resources i had already created on AWS manually. I deleted the twin-api function and the twin-api-gateaway. I also emptied and then deleted both twin-frontend bucket and twin-memory bucket. And lastly disabling and deleting the cloudfront distribution.

Next Ill be using Terraform to create environment going forward. The idea is to create infrastructure services by writing code to describe the configuration of the services. This whole approach is called Infrastructure as code IAC. It is automated so everything is already handled and it is also repeatable. We can run it once and then run it again as often as we like. 

[Terraform is just one type of Infrastructure as Code. AWS itself has a product called CDK which is built specifically for AWS. But terraform can work with other providers as well] 

- A provider in terraform is like a cloud provider. 
- Variable is a parameter which controls the deployment [for example the bedrock model ID] 
- Resource [The infrastructure consists of a number of different resources for example S3]
- state [what is actually at the moment deployed on the live infrastruture and its stored in private ]
- Workspace  

Then after updating gitignore the next step was to create the terraform configuration. 


-- Now Terraaform maintains a state file which records the infrastructure it manages. This file basically helps Terraform understand which resources already exist and what changes are needed when the configuration is updated. For my project this file was stored in amazon S3 instead of being managed only on my local machine. The S3 bucket stores the Terraform state, while DynamoDB is used for state locking - State locking helps prevent multiple Terraform operations from modifying the same state at the same time.  

I worked on using deployment scripts to automate the process of setting up the Digital Twin on AWS. First I packaged the backend code into a Lambda deployment zip file. After the infrastructure was created, the deployment script retrieved important outputs such as the API Gateway URL and the frontend S3 bucket name.
The frontend needed the API Gateway URL so that it could send requests to the correct backend.

So the deployment process - 

First the lambda deployment package was built --> Terraform was initialised --> and then the terraform configuration was applied to AWS --> the API Gateway URL and the frontend S3 bucket name were retrieved --> And then the frontend was configured with the backend API URL --> the frontend dependencies were installed --> The next.js frontend was built --> then the generated frontend files were uploaded on S3 --> And then finally, the Cloudfront URL used to access the deployed application was retrieved. 

Next, Since i was working on windows I used powershell scripts to perform the deployment process. This whole thing helped me understand that automation scripts depend not only on the cloud services being used but also on the operating system and execution environment. 


Now the concept of Terraform workspaces is that they allow the same infrastructure configuration to manage separate environments. So for example a project can have dev for development, test for testing, prod for production. 

Each workspace maintains its own Terraform state, allowing Terraform to track resources separately for each environment. So the same configuration can be used to create different environments without mixing their infrastructure state.

While following the course, i encountered a problem. The course expected the deployment script to use an environment-specific workspace such as dev. However, my deployment script selected the default workspace. This meant that the resources were deployed using the default Terraform workspace even though their names included the dev environment prefix. I initially encountered problems because the destruction workflow attempted to select the dev workspace, which did not contain the state used by my deployment. 

-- So the resource names and Terraform workspaces are not the same thing. The resource name may contain an environment label, but Terraform uses the workspace and backend configuration to determine which state it is working with.

The next step was automating Infrastructure Cleanup with Github Actions. 

-After deploying the application, I also worked on automating the destruction of the AWS resources.

This was important because leaving cloud resources running after testing can lead to unnecessary costs.

I used GitHub Actions to run the cleanup process through a workflow that could be triggered from the GitHub repository.
The workflow was intended to execute the destruction script, empty the required S3 buckets, and use Terraform to destroy the infrastructure it had created.
However, the initial cleanup workflow did not work correctly, and I had to troubleshoot several issues.

ISSUE 1:
First issue was that the original Github Actions workflow wanted to execute destroy.sh (Bash Destruction Script) But since i was using windows i had made destroy.ps1 instead of the bash script expected by the workflow. This caused the workflow to fail because it could not find the required script.

FIX 1: 
So I modified the workflow to use a Windows runner and execute the PowerShell destruction script. This allowed the workflow to use the script that was actually present in my project. 

ISSUE 2:
The destruction workflow then encountered an invalid AWS region error. The AWS region value was masked or unavailable in the workflow environment, which meant Terraform and the AWS commands could not initialize correctly.

FIX 2:
I explicitly configured the AWS region in the destruction workflow and PowerShell environment as ap-south-1.

ISSUE 3: 
The next issue occurred when the destruction script attempted to select the dev Terraform workspace. However, my deployment had actually used the default workspace. 

FIX 3: 
I changed the destruction script to select the default workspace.

ISSUE 4: 
After fixing the workspace issue, Terraform destruction failed because the Lambda deployment package was missing. Even though the purpose of the workflow was to destroy the infrastructure, Terraform still needed to evaluate the configuration. Since the ZIP file was missing, Terraform could not complete that process. 
FIX 4:
I updated the GitHub Actions destruction workflow to prepare the Lambda deployment package before running Terraform destruction.

*The next very important part of the cleanup process was handling the S3 buckets. The frontend bucket contained the deployed frontend files, while the memory bucket stored conversation data.S3 buckets cannot be deleted directly if they still contain objects. Because of this, the destruction script first emptied the frontend and memory buckets before running Terraform destruction. 

*** I learned that infrastructure automation requires both deployment and destruction to be handled properly.

It is not enough to create resources successfully. A reliable deployment setup should also allow those resources to be tracked, managed, and removed when they are no longer needed.

--------------------------------------------------------------------------------

The next phase was CI/CD with GitHub Actions (Continuous Integration and Continuous Delivery/Deployment .... It's a way of automating the process of testing, preparing, and deploying code so developers don't have to manually perform every step.)

By connecting GitHub with AWS and Terraform, infrastructure deployment and destruction can be handled through workflows instead of having to run every step manually.

While working on the destroy workflow, I encountered several issues, including the workflow using a script designed for a different operating system, incorrect Terraform workspace selection, AWS region configuration problems, and a missing Lambda deployment package required by Terraform. Debugging these issues helped me understand that an automated workflow depends on more than just the workflow file itself. The scripts, Terraform configuration, state management, environment settings, and required deployment files must all work together correctly for the process to succeed.

Another important learning was that infrastructure automation requires both deployment and destruction to be handled properly. Successfully creating resources is only one part of the process. A reliable setup should also allow infrastructure to be tracked, managed, and safely removed when it is no longer needed.