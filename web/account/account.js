const baseURL = "/api"
const token = localStorage.getItem("token");

async function check_token() {
    try{
    response = await fetch(`${baseURL}/check-token`, {
            method: "GET",
            headers: {
                    "Authorization": `Bearer ${token}`
                }
        });
        if (response.status == 401) {
            window.location.replace("/login");
        }    
    } catch(error){
        console.error(`Status code: ${error.status}. Detail: ${error}`);
    }
}

check_token();
const checkTokenInterval = setInterval(async () => {
    await check_token(token); 
}, 1_800_000) 

async function getUser() {
    try {
        const response = await fetch(`${baseURL}/account`, {
        headers: {
            "Authorization": `Bearer ${token}`}
        });
        if (!response.ok) {
            throw new Error(response.status);
        }
        const user = (await response.json())["user"];
        if (!user) {
            throw new Error(`No user object found! User: ${user}`);
        }
        console.log(user);
        return user;
    }
    catch(error) {
        console.error(error);
    }
}


let screenshotDeleteId = null;
let screenshotDeletedName = null;
let screenshotUrl = null;

const deleteScreenshotDiv = document.getElementById("delete-screenshot-div")
async function loadAccountPage(){
    const usernameHeader = document.getElementById("username");
    const screenshotTemplate = document.getElementById("template-screenshot");
    const screenshots = document.getElementById("screenshots");
    const user = await getUser();
    
    console.log(user["screenshots"]);
    usernameHeader.textContent = user["username"];
    const screenshotsElements = screenshots.getElementsByClassName("screenshot-div")
    console.log(screenshotsElements)
    while (screenshotsElements[0]){
        screenshots.removeChild(screenshotsElements[0]);
    }
    for (const [index, screenshot] of user["screenshots"].entries()) {    
        if (screenshot["is_deleted"] == true){
            continue;
        }    
        const newScreenshot = screenshotTemplate.content.cloneNode(true);
        newScreenshot.querySelector("p").textContent = screenshot["name"];
        newScreenshot.querySelector("img").setAttribute("src", `../${screenshot["image_url"]}`);
        newScreenshot.querySelector("button").addEventListener("click", async () => {
            deleteScreenshotDiv.style.display = "flex";
            screenshotDeleteId = screenshot["id"];
            screenshotDeletedName = screenshot["name"];
            screenshotUrl = screenshot["image_url"];
            document.getElementById("screenshot-to-delete").setAttribute("src", `../../${screenshotUrl}`)
            document.getElementById("delete-screenshot-header").textContent = `Are you sure you want to delete screenshot named "${screenshotDeletedName}"?`;
        });
        screenshots.appendChild(newScreenshot);
        console.log(newScreenshot, index);
    }
}

const confirmDeletionIconTop = document.getElementById("confirm-deletion-icon-top");
const screenshotToDelete = document.getElementById("screenshot-to-delete");
const confirmDeletionButton = document.getElementById("confirm-deletion");

confirmDeletionButton.addEventListener('click', async () => {
    try{
        console.log(screenshotDeleteId);
        const APIBody = {screenshot_ids: [screenshotDeleteId]};
        console.log(APIBody)
        if (!screenshotDeleteId){
            return;
        }
        confirmDeletionIconTop.style.animation = "deleteScreenshotIconAnim 2s linear 0ms 1";
        const screenshotsAnimation = screenshotToDelete.getAnimations()[0];
        
        screenshotsAnimation.play();
        confirmDeletionButton.setAttribute("disabled", "true")  
        closeDeletionDivButton.setAttribute("disabled", "true");
        cancelDeletionButton.setAttribute("disabled", "true");
        response = await fetch(`${baseURL}/screenshots/delete`, {
            method: "PATCH",
            headers: {
                "Content-Type": "application/json",
                "Authorization": `Bearer ${token}`
            },
            body: JSON.stringify(APIBody)
        });
        if (!response){
            const data = await response.json(); 
            throw new Error(`Error: ${response.status}. Body: ${data}`);
        }
        screenshotsAnimation.addEventListener("finish", async () => {
            setTimeout(() => {
                console.log("finished")
                deleteScreenshotDiv.style.display = "none";
                confirmDeletionIconTop.style.animation = "";
                confirmDeletionButton.removeAttribute("disabled");
                closeDeletionDivButton.removeAttribute("disabled");
                cancelDeletionButton.removeAttribute("disabled");
                loadAccountPage();
                message(`Screenshot "${screenshotDeletedName}" was successfully deleted`)
            }, 100)
        })  
    } catch(error){
        console.error(error);
    }
})
loadAccountPage();

const closeDeletionDivButton = document.getElementById("close-button");
const cancelDeletionButton = document.getElementById("cancel-deletion")

closeDeletionDivButton.addEventListener("click", () => {
    deleteScreenshotDiv.style.display = "none";
})

cancelDeletionButton.addEventListener("click", () => {
    deleteScreenshotDiv.style.display = "none";
})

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

let queue = 0;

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