const token = localStorage.getItem("token");
const baseURL = '/api'

async function check_token() {
    if (token !== "undefined" && token !== "null") {    
        response = await fetch(`${baseURL}/check-token`, {
            method: "GET",
            headers: {
                    "Authorization": `Bearer ${token}`
                }
        });
        if (response.status && response.status != 401) {
            console.log("hello");
            window.location.replace("/account");
        }    
    }
}

check_token();

const loginForm = document.getElementById("login-screen");
const emailLoginInput = document.getElementById("login-email-input");
const passwordLoginInput = document.getElementById("login-password-input");
const signUpScreenButton = document.getElementById("sign-up-screen-button");
const loginButton = document.getElementById("login-button");

const registerForm = document.getElementById("register-screen");
const emailRegisterInput = document.getElementById("register-email-input");
const passwordRegisterInput = document.getElementById("register-password-input");
const loginScreenButton = document.getElementById("login-screen-button");
const registerButton = document.getElementById("register-button");

//Event listeners
loginForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    loginButton.setAttribute("disabled", "")
    const email = emailLoginInput.value.trim();
    const password = passwordLoginInput.value.trim();
    await login(email, password);
});

registerForm.addEventListener("submit", async (event) => {
    event.preventDefault();
    const email = emailRegisterInput.value.trim();
    const password = passwordRegisterInput.value.trim()
    registerButton.setAttribute("disabled", "");
    try{
        const response = await fetch(`${baseURL}/register`, {
            method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({
                "username": email,
                "password": password
            })
        });
        if (!response.ok){
            const error = new Error(`Error! Couldn't register. Status code:${response.status}. Detail: ${response.statusText}`);
            error.status = response.status;
            throw error;
        }
        const responseBody = await response.json();
        if (parseInt(responseBody["id"]) != NaN){
            await login(email, password);
        }
    } catch(error){
        if (error.status == 400){
            message("Error! Username alredy in use!");
        }
        console.error(error);
    } finally{
        setTimeout(() => {
            registerButton.removeAttribute("disabled");
        }, 2000)
    }
});

signUpScreenButton.addEventListener("click", () => {
    registerForm.style.display = "flex";
    loginForm.style.display = "none";
});

loginScreenButton.addEventListener("click", () => {
    loginForm.style.display = "flex";
    registerForm.style.display = "none";
})

//Functions
async function login(email, password) {
    try{
        console.log(email, password, {"username": email, "password": password})
        const response = await fetch(`${baseURL}/login`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json"},
            body: JSON.stringify({"username": email, "password": password})
        });
        if (!response.ok) {
            const error = new Error(`Error! Couldn't login. Status code: ${response.status}. Detail: ${response.statusText}`)
            error.status = response.status
            throw error;
        }

        const responseBody = await response.json();
        const token = responseBody["token"];

        localStorage.setItem("token", token);

        window.location.href = "/account";
    }
    catch(error) {
        console.error(error);
        if (error.status == 400){
            message("Error! Wrong login or password!");
        }
    } finally{
        setTimeout(() => {
            loginButton.removeAttribute("disabled");
        }, 2000)
    }
}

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