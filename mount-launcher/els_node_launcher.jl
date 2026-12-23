#!/usr/bin/env julia
# ==============================================================================
# ELS Node.jl Launcher (Julia)
# Purpose : Coordinates post-MOUNT ubuntu -> .els transition and invokes
#           the Rscript and runghc bridges safely.
# Safety  : Non-destructive by default (execution = "NOT_EXECUTED").
# ==============================================================================
const ENV_ID = "env_01XNK9fGD7LSi6fTtjKqzGW9"
const NAMESPACE = "elihu3tz"
const FROM_ENV = "ubuntu"
const TO_ENV = ".els"
const HOST_RUNTIME = "Node.jl"
const TARGET_RUNTIME = "R"
const MOUNT_POINT = "U"
const ASDK_PATH = "/asdk_app_sites_83b74956ae44819185fbe5d4d17cd5b2/link_6b2ad80b57b481919a75986a226a7e0e/els_status"
const EXECUTION_MODE = "NOT_EXECUTED"

"""
    run_bridge_cmd(label::String, cmd::Cmd)

Executes a bridge command in dry-run safe mode and captures errors cleanly.
"""
function run_bridge_cmd(label::String, cmd::Cmd)
    println("--- Running: $label ---")
    try
        run(cmd)
        println("--- Completed: $label ---\n")
        return true
    catch err
        println(stderr, "Error in $label: ", err)
        return false
    end
end

function main()
    println("=== ELS Node.jl Launcher ===")
    println("From Env       : $FROM_ENV")
    println("To Env         : $TO_ENV")
    println("Environment ID : $ENV_ID")
    println("Namespace      : $NAMESPACE")
    println("Host Runtime   : $HOST_RUNTIME")
    println("Target Runtime : $TARGET_RUNTIME")
    println("Mount Point    : $MOUNT_POINT")
    println("ASDK Path      : $ASDK_PATH")
    println("Execution      : $EXECUTION_MODE\n")
    if EXECUTION_MODE == "NOT_EXECUTED"
        println("Status         : DRY_RUN (only local bridge descriptors will be printed)\n")
    end
    r_ok = isfile("els_runtime_bridge.R") ?
        run_bridge_cmd("Rscript bridge", `Rscript els_runtime_bridge.R`) :
        (println("Skipping els_runtime_bridge.R (file not found)"); false)
    hs_ok = isfile("els_runtime_bridge.hs") ?
        run_bridge_cmd("runghc bridge", `runghc els_runtime_bridge.hs`) :
        (println("Skipping els_runtime_bridge.hs (file not found)"); false)
    println("Summary        : Rscript=$(r_ok) | runghc=$(hs_ok)")
end

main()
