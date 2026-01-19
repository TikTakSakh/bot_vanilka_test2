module.exports = {
    apps: [{
        name: "tg-bot",
        script: "main.py",
        interpreter: "./.venv/bin/python3", // Use the virtual environment Python
        args: "", // Pass any arguments if needed
        instances: 1,
        autorestart: true,
        watch: false,
        max_memory_restart: "1G",
        force: true, // Force restart if script exits
        env: {
            PYTHONUNBUFFERED: "1", // Important for seeing logs in real-time
            // NODE_ENV: "production",
            // You can also add other env vars here if .env isn't picked up, 
            // but dotenv in code should handle .env file
        }
    }]
}
