#!/usr/bin/env bash

function check_flake8 {
    PYTHON_FILES=$(find -name "*.py")
    echo "[--][GIT][PRE-COMMIT] Checking for flake8"
    # PYTHONG files is not empty
    if [ -z "${PYTHON_FILES}" ]; then
      echo "No python files to check"
    else
      flake8 ${PYTHON_FILES}
      if [ $? -ne 0 ]; then
        echo "flake8 failed, please fix the errors."
      echo "[KO] Flake8 failed"
        exit 1
      fi
    fi
    echo "[OK] flake8 passed"
    exit 0
  }


function check_black {
    PYTHON_FILES=$(find -name "*.py")
    echo "[--][GIT][PRE-COMMIT] Checking for black"
    if [ -z "${PYTHON_FILES}" ]; then
      echo "No python files to check"
    else
      black ${PYTHON_FILES}
      if [ $? -ne 0 ]; then
        echo "black failed, please fix the errors."
      echo "[KO] Black failed"
        exit 1
      fi
    fi
    echo "[OK] black passed"
    exit 0
}

check_black
check_flake8
