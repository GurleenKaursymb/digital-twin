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