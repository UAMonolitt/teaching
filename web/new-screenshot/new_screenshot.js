//User check
const baseURL = "/api"
const token = localStorage.getItem("token");

async function checkToken() {
    const token = localStorage.getItem("token");
    if (!token) {
        window.location.replace("/login");
    } else{
        try{
                const response = await fetch(`${baseURL}/check-token`,{
                headers: {
                    "Authorization": `Bearer ${token}`
                }}
            );
            if (response.status == 401){
                window.location.replace("/login");
            }
            if (!response.status){
            throw new Error(response);
            }
        } catch(error){
        console.log(`Error! Status: ${error.status}. Detail: ${error}`);
        }
    }
}

checkToken();

const checkTokenInterval = setInterval(async () => {
    await checkToken(token); 
}, 900_000) 

//Variables
const newScreenshotForm = document.getElementById("new-screenshot-form");
const newScreenshotButton = document.getElementById("new-screenshot-button");
const screenshotNameInput = document.getElementById("screenshot-name-input");
const screenshotURLInput = document.getElementById("screenshot-url-input");

const newScreenshotDiv = document.getElementById("new-screenshot-div");
const closeNewScreenshotDiv = document.getElementById("close-new-screenshot-div");
const okNewScreenshotDiv = document.getElementById("ok-new-screenshot-div");
const newScreenshotImg = document.getElementById("new-screenshot-img");
const newScreenshotName = document.getElementById("new-screenshot-name");

let queue = 0;

//Event listeners
newScreenshotForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    
    console.log("new-screenshot");

    newScreenshotButton.setAttribute("disabled", "true");

    const screenshotName = screenshotNameInput.value.trim();
    const screenshotURL = screenshotURLInput.value.trim();
    const JSONBody = {"url": screenshotURL};

    if (screenshotName && screenshotName.length >= 2 && screenshotName.length <= 150){
        JSONBody["screenshot_name"] = screenshotName;
    } else {
        message("Couldn't make a new screenshot. Make sure that screenshot name has minimum length of 2 and maxinmum length of 150 characters.")
        return;
    }
    try{
        const response = await fetch(`${baseURL}/screenshots/new`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
                "Authorization": `Bearer ${token}`
            },
            body: JSON.stringify(JSONBody)
        });
        if (!response.ok){
            error = new Error(`HTTP Error! Status code: ${response.status}. Message: ${response.statusText}`);
            error.status = response.status;
            throw error;
        }
        const responseBody = (await response.json())["screenshot"];
        message("Successfully made a new screenshot.")
        console.log(responseBody["image_url"]);
        newScreenshotImg.setAttribute("src", `../../${responseBody["image_url"]}`);
        newScreenshotName.textContent = responseBody["screenshot_name"];
        newScreenshotDiv.style.display = "flex";
        newScreenshotButton.removeAttribute("disabled");
    } catch(error){
        console.error(error);
        if (error.status == 404){
            message("Couldn't save a new screenshot. Not existing URL!");
            setTimeout(() => {
                newScreenshotButton.removeAttribute("disabled");
            }, 2000)
        }
    }
    
})

closeNewScreenshotDiv.addEventListener("click", () => {
    newScreenshotDiv.style.display = "none";
})

okNewScreenshotDiv.addEventListener("click", () => {
    newScreenshotDiv.style.display = "none";
})

//Funcitons
function setMessagesDiv() {
    const messagesDiv = document.getElementById("messages");
    console.log(messagesDiv.children.length - 1, (messagesDiv.children.length - 1) * 10)
    messagesDiv.style.height = `${(messagesDiv.children.length-1) * 10}%`;
    messagesDiv.style.gridTemplateRows = "1fr ".repeat(messagesDiv.children.length-1);
}

function makeMessage(message) {
    const messageTemplate = document.getElementById("message");
    const newMessage = messageTemplate.content.cloneNode(true);
    const messagesDiv = document.getElementById("messages");
    
    const messageButton = newMessage.getElementById("messageN");
    const timebarDiv = newMessage.getElementById("timebar-div");
    const messageText = newMessage.getElementById("message-text");
    
    const currentMessage = messagesDiv.children.length - 1
    
    messageButton.setAttribute("id", `messageN${currentMessage}`)
    timebarDiv.setAttribute("id", `timebar-divN${currentMessage}`)
    messageText.setAttribute("id", `message-textN${currentMessage}`)
    
    messagesDiv.appendChild(newMessage);
    
    setMessagesDiv();
    
    console.log(currentMessage, messageButton, `messageN${currentMessage}`)
    messageButton.style.display = "flex";
    messageText.textContent = message;
    let currentWidth = 0;
    timebarDiv.style.width = "0%";
    const timebarInterval = setInterval(() => {
        currentWidth += 0.25;
        timebarDiv.style.width = `${currentWidth}%`
        console.log()
        if (currentWidth >= 100){
            clearInterval(timebarInterval);
            messagesDiv.removeChild(messageButton)
            setMessagesDiv();
        }
    }, 10)
    messageButton.addEventListener("click", () => {
        clearInterval(timebarInterval);
        const messagesDiv = document.getElementById("messages");
        messagesDiv.removeChild(messageButton)
        setMessagesDiv();
    })
}


function message(messageText) {
    queue += 1;
    const myQueue = queue;
    const messagesDiv = document.getElementById("messages");
    const messages = messagesDiv.getElementsByTagName("button")
    if (messages.length < 3) {
        makeMessage(messageText);
        queue -= 1;
        return;
    }
    const checkInterval = setInterval(() => {
        if (messages.length < 3) {
            setTimeout(() => {
                if (messages.length < 3){
                    clearInterval(checkInterval);
                    makeMessage(messageText);                    
                    queue -= 1;
                    return;
                }
            }, myQueue*10);
        }
    },
    100)
}