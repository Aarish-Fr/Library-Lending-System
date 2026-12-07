# FROM says which ready made to start from, as the container doesnt know anything about the host machine
FROM python:3.11-slim 

# works inside the app folder in the image from now onwards
WORKDIR /app

# copy th .toml file into the image in folder /app (.)
# than copy create a folder app/src, inside this folder copy your src folder
COPY pyproject.toml .
COPY src ./src

# this runs the command during build. pip install means install the project inside the current folder
RUN pip install --no-cache-dir .

# copies the alembic which will be needed to run the migration inside the container
COPY alembic.ini .
COPY alembic ./alembic

# CMD is the command which will run when the container starts (not at the build time)
CMD ["uvicorn", "library_lending.main:app", "--host", "0.0.0.0", "--port", "8000"]